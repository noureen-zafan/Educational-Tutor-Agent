import os, pathlib, pytest
from contracts.models import ALL_TAGS

SQL = (pathlib.Path(__file__).parent.parent / "db" / "schema.sql").read_text()


def test_sql_lists_match_models():
    for tag in ALL_TAGS:
        assert f"'{tag}'" in SQL, f"tag {tag} missing from schema.sql"
    for word in ["sorting", "graph_traversal", "gradient_descent", "easy", "medium", "hard",
                 "mcq", "short_answer", "explain", "trace_steps"]:
        assert f"'{word}'" in SQL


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
        aid = c.execute("""INSERT INTO attempts (student_id, question_id, answer, score, max_score, is_correct,
                           feedback, criteria_results, trace_id) VALUES ('s_001','q1','a',6,10,false,'f','[]','t1')
                           RETURNING attempt_id""").fetchone()[0]
        c.execute("INSERT INTO attempt_misconceptions VALUES (%s,'wrong_pass_count')", (aid,))
        c.execute("INSERT INTO topic_mastery (student_id, topic, mastery, attempts) VALUES ('s_001','sorting',0.6,1)")
        c.execute("INSERT INTO ask_log (student_id, message, answer, trace_id) VALUES ('s_001','m','a','t2')")
        for bad in ["INSERT INTO attempt_misconceptions VALUES (%s,'made_up_tag')",
                    "INSERT INTO topic_mastery (student_id, topic, mastery) VALUES ('s_001','graph_traversal',1.5)"]:
            with pytest.raises(CheckViolation):
                c.execute(bad, (aid,) if "%s" in bad else None)
        with pytest.raises(CheckViolation):
            c.execute("""INSERT INTO attempts (student_id, question_id, answer, score, max_score, is_correct,
                         feedback, criteria_results, trace_id) VALUES ('s_001','q1','a',11,10,true,'f','[]','t3')""")
