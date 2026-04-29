import sys, os
sys.path.append(os.path.dirname(os.path.dirname(os.path.dirname(__file__))))
from backend.database import engine
from sqlalchemy import inspect, text

def ensure():
    insp = inspect(engine)
    print('tables:', insp.get_table_names())
    if 'retention_status' not in insp.get_table_names():
        print('retention_status table missing')
    else:
        cols = [c['name'] for c in insp.get_columns('retention_status')]
        print('columns before:', cols)
        with engine.connect() as conn:
            try:
                conn.execute(text('ALTER TABLE retention_status ADD COLUMN churn_probability FLOAT'))
                print('added churn_probability')
            except Exception as e:
                print('add churn error:', e)
            try:
                conn.execute(text("ALTER TABLE retention_status ADD COLUMN shap_explanation JSON"))
                print('added shap_explanation')
            except Exception as e:
                print('add shap error:', e)
        cols2 = [c['name'] for c in inspect(engine).get_columns('retention_status')]
        print('columns after:', cols2)

if __name__ == '__main__':
    ensure()
