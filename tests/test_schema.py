import os, pathlib, pytest
from contracts.models import ALL_TAGS, COURSE_TOPIC_PATTERN

SQL = (pathlib.Path(__file__).parent.parent / "db" / "schema.sql").read_text()


def test_sql_lists_match_models():
    for tag in ALL_TAGS:
        assert f"'{tag}'" in SQL, f"tag {tag} missing from schema.sql"
    for word in ["easy", "medium", "hard", "mcq", "short_answer", "explain", "trace_steps"]:
        assert f"'{word}'" in SQL


def test_topic_columns_accept_a_course_id():
    # v1.2: the three topic columns accept any course ID, so a quiz and a mastery
    # row can be keyed by a course added through the Course Library. The taught
    # topics are valid values because they match the same pattern.
    assert SQL.count(COURSE_TOPIC_PATTERN) == 3, "questions, topic_mastery and ask_log must share the pattern"
    for topic in ("sorting", "graph_traversal", "gradient_descent"):
        assert f"'{topic}'" not in SQL, "topics are validated by pattern, not by a fixed list"


DB = os.environ.get("DATABASE_URL")
pytestmark_db = pytest.mark.skipif(not DB, reason="set DATABASE_URL to run database tests")


@pytestmark_db
def test_schema_applies_and_enforces_rules():
    import psycopg
    from psycopg.errors import CheckViolation
    with psycopg.connect(DB, autocommit=True) as c:
        c.execute("DROP SCHEMA public CASCADE; CREATE SCHEMA public")
        c.execute(SQL)
        c.execute(SQL)  # re-running must be safe
        c.execute("INSERT INTO students VALUES ('s_001')")
        c.execute("""INSERT INTO questions (question_id, topic, subtopic, difficulty, type, body, schema_version)
                     VALUES ('q1','sorting','bubble_sort','easy','short_answer','{}','1.0')""")
        # v1.2: a course ID is a valid question and mastery topic.
        c.execute("""INSERT INTO questions (question_id, topic, subtopic, difficulty, type, body, schema_version)
                     VALUES ('q2','ml_foundations','course_material_term','easy','short_answer','{}','1.2')""")
        aid = c.execute("""INSERT INTO attempts (student_id, question_id, answer, score, max_score, is_correct,
                           feedback, criteria_results, trace_id) VALUES ('s_001','q1','a',6,10,false,'f','[]','t1')
                           RETURNING attempt_id""").fetchone()[0]
        c.execute("INSERT INTO attempt_misconceptions VALUES (%s,'wrong_pass_count')", (aid,))
        c.execute("INSERT INTO topic_mastery (student_id, topic, mastery, attempts) VALUES ('s_001','sorting',0.6,1)")
        c.execute("INSERT INTO topic_mastery (student_id, topic, mastery, attempts) VALUES ('s_001','ml_foundations',0.4,2)")
        c.execute("INSERT INTO ask_log (student_id, message, answer, trace_id) VALUES ('s_001','m','a','t2')")
        for bad in ["INSERT INTO attempt_misconceptions VALUES (%s,'made_up_tag')",
                    "INSERT INTO topic_mastery (student_id, topic, mastery) VALUES ('s_001','graph_traversal',1.5)",
                    "INSERT INTO topic_mastery (student_id, topic, mastery) VALUES ('s_001','Optimization Course',0.5)",
                    """INSERT INTO questions (question_id, topic, subtopic, difficulty, type, body, schema_version)
                       VALUES ('q3','Optimization Course','x','easy','short_answer','{}','1.2')"""]:
            with pytest.raises(CheckViolation):
                c.execute(bad, (aid,) if "%s" in bad else None)
        with pytest.raises(CheckViolation):
            c.execute("""INSERT INTO attempts (student_id, question_id, answer, score, max_score, is_correct,
                         feedback, criteria_results, trace_id) VALUES ('s_001','q1','a',11,10,true,'f','[]','t3')""")


def test_no_semicolon_inside_a_sql_comment():
    # PostgresStore.apply_schema splits the file on ";" and executes each piece, so a
    # semicolon inside a comment cuts the comment in half and the rest is sent to
    # Postgres as a statement. That is how a docs-only comment broke CI once.
    for number, line in enumerate(SQL.splitlines(), start=1):
        if line.lstrip().startswith("--"):
            assert ";" not in line, f"db/schema.sql line {number} is a comment containing ';'"


def test_split_statements_all_start_with_sql():
    statements = [s.strip() for s in SQL.split(";") if s.strip()]
    for statement in statements:
        first = next(line for line in statement.splitlines() if line.strip() and not line.lstrip().startswith("--"))
        assert first.split()[0].upper() in {
            "BEGIN", "COMMIT", "CREATE", "ALTER", "INSERT", "DROP", "DO", "COMMENT", "GRANT", "SET",
        }, f"unexpected statement start: {first[:60]}"
