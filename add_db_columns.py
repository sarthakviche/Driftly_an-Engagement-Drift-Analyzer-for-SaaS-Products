import sys
sys.path.insert(0, 'd:/development/driftly')

from backend.database import engine
from sqlalchemy import text, inspect

def add_missing_columns():
    """Add churn_probability and shap_explanation columns to retention_status table"""
    insp = inspect(engine)
    
    if 'retention_status' not in insp.get_table_names():
        print("ERROR: retention_status table does not exist!")
        return False
    
    existing_cols = {c['name'] for c in insp.get_columns('retention_status')}
    print(f"Existing columns: {existing_cols}")
    
    with engine.begin() as conn:
        if 'churn_probability' not in existing_cols:
            try:
                conn.execute(text('ALTER TABLE retention_status ADD COLUMN churn_probability FLOAT'))
                print("✓ Added churn_probability column")
            except Exception as e:
                print(f"✗ Error adding churn_probability: {e}")
                return False
        else:
            print("✓ churn_probability already exists")
        
        if 'shap_explanation' not in existing_cols:
            try:
                conn.execute(text('ALTER TABLE retention_status ADD COLUMN shap_explanation JSON'))
                print("✓ Added shap_explanation column")
            except Exception as e:
                print(f"✗ Error adding shap_explanation: {e}")
                return False
        else:
            print("✓ shap_explanation already exists")
    
    # Verify
    insp = inspect(engine)
    final_cols = {c['name'] for c in insp.get_columns('retention_status')}
    print(f"Final columns: {final_cols}")
    
    if 'churn_probability' in final_cols and 'shap_explanation' in final_cols:
        print("\n✓ All columns added successfully!")
        return True
    else:
        print("\n✗ Some columns are still missing")
        return False

if __name__ == "__main__":
    add_missing_columns()
