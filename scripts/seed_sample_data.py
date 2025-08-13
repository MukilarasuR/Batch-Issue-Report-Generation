# scripts/seed_sample_data.py
import sys
import os
from datetime import datetime, date, time, timedelta
from decimal import Decimal

# Ensure project root is in path
sys.path.append(os.path.dirname(os.path.dirname(__file__)))

from app.db.session import engine, Base, SessionLocal
from app.db import models
# Alternative database reset method
# Add this function to your seed_sample_data.py if the main reset_db() still fails

def reset_db_postgresql():
    """Alternative reset method specifically for PostgreSQL with foreign key constraints."""
    try:
        # Import all models to ensure they're registered
        from app.db import models
        from sqlalchemy import text, inspect
        
        print("🔄 Starting PostgreSQL database reset...")
        
        with engine.connect() as conn:
            # Start a transaction
            trans = conn.begin()
            
            try:
                # Disable foreign key checks
                conn.execute(text("SET session_replication_role = replica;"))
                
                # Get all table names
                inspector = inspect(engine)
                table_names = inspector.get_table_names()
                
                # Drop all tables
                for table_name in table_names:
                    print(f"  🗑️  Dropping table: {table_name}")
                    conn.execute(text(f"DROP TABLE IF EXISTS {table_name} CASCADE"))
                
                # Re-enable foreign key checks
                conn.execute(text("SET session_replication_role = DEFAULT;"))
                
                # Commit the transaction
                trans.commit()
                print("✅ All tables dropped successfully")
                
            except Exception as e:
                trans.rollback()
                raise e
        
        # Create all tables fresh
        Base.metadata.create_all(bind=engine)
        print("✅ Database reset and tables created.")
        
    except Exception as e:
        print(f"❌ PostgreSQL reset failed: {str(e)}")
        raise


def reset_db_manual():
    """Manual reset by dropping tables in dependency order."""
    try:
        from sqlalchemy import text
        
        print("🔄 Starting manual table reset...")
        
        # Define tables in reverse dependency order (child tables first)
        tables_to_drop = [
            "tbl_box_event",
            "tbl_qc_check_value", 
            "tbl_chef_check_value",
            "tbl_nutritional_facts_value",
            "tbl_batch_quality_manager",
            "tbl_batch_team",
            "tbl_batch_ingredient",
            "tbl_batch_issue",
            "tbl_critical_findings",
            "tbl_batch_history",
            "tbl_box",
            "tbl_batch",
            "tbl_product_ingredient",
            "tbl_batch_product_ingredients",
            "tbl_nutritional_facts",
            "tbl_quality_check",
            "tbl_qc_template",
            "tbl_team_members",
            "tbl_product",
            "tbl_batch_locations",
            "tbl_user",
            "tbl_company"
        ]
        
        with engine.connect() as conn:
            trans = conn.begin()
            try:
                for table in tables_to_drop:
                    try:
                        conn.execute(text(f"DROP TABLE IF EXISTS {table} CASCADE"))
                        print(f"  ✅ Dropped: {table}")
                    except Exception as e:
                        print(f"  ⚠️  Could not drop {table}: {str(e)}")
                
                trans.commit()
                print("✅ Manual table drop completed")
            except Exception as e:
                trans.rollback()
                raise e
        
        # Create all tables fresh
        Base.metadata.create_all(bind=engine)
        print("✅ Database reset and tables created.")
        
    except Exception as e:
        print(f"❌ Manual reset failed: {str(e)}")
        raise

def seed():
    session = SessionLocal()
    
    try:
        now = datetime.now()
        today = date.today()

        # 1. Companies
        print("🏢 Creating companies...")
        companies = [
            models.Company(name="FreshFoods Ltd"),
            models.Company(name="GreenHarvest Inc"),
            models.Company(name="UrbanEats Co"),
            models.Company(name="NaturePure Foods"),
            models.Company(name="HealthyBites"),
        ]
        session.add_all(companies)
        session.commit()

        # 2. Users
        print("👥 Creating users...")
        users = [
            models.User(name="Mukilarasu", email="mukilarasu0923@gmail.com", role="Chef", fk_company_id=1),                             # Mukilarasu - Chef 
            models.User(name="Balavedhaa", email="sak31bala@gmail.com", role="QC Manager", fk_company_id=1),                            # Balavedhaa - QC Manager
            models.User(name="Abhijithsantosh", email="abhijithsantosh234@gmail.com", role="Production Manager", fk_company_id=2),      # Abhijithsantosh - Production Manager
            models.User(name="Vikky", email="vickyvigneswaran007@gmail.com", role="Quality Inspector", fk_company_id=3),                # Vikky - Quality Inspector
            models.User(name="Rukksana", email="ruk2320@gmail.com", role="Chef", fk_company_id=4),                                      # Rukksana - Chef   
            models.User(name="Parasakthi", email="parasakthikumark@gmail.com", role="Team Lead", fk_company_id=5),                      # Parasakthi - Team Lead
        ]
        session.add_all(users)
        session.commit()

        # 3. Locations
        print("📍 Creating locations...")
        locations = [
            models.Location(fk_company_id=1, location_name="Central Kitchen", longitude=77.5946, latitude=12.9716, 
                          description="Main production hub"),
            models.Location(fk_company_id=1, location_name="Warehouse A", longitude=77.7000, latitude=13.0000, 
                          description="Primary storage"),
            models.Location(fk_company_id=2, location_name="Packing Unit", longitude=78.4867, latitude=17.3850, 
                          description="Unit for packing goods"),
            models.Location(fk_company_id=3, location_name="Distribution Center", longitude=72.8777, latitude=19.0760, 
                          description="For dispatch and delivery"),
            models.Location(fk_company_id=4, location_name="Cold Storage", longitude=80.2707, latitude=13.0827, 
                          description="Preserves perishable goods"),
        ]
        session.add_all(locations)
        session.commit()

        # 4. Products
        print("🥬 Creating products...")
        products = [
            models.Product(fk_company_id=1, product_name="Organic Bread", description="Whole wheat organic bread"),
            models.Product(fk_company_id=1, product_name="Fresh Salad", description="Mixed greens with dressing"),
            models.Product(fk_company_id=2, product_name="Fruit Juice", description="Freshly squeezed juice"),
            models.Product(fk_company_id=3, product_name="Vegan Burger", description="Plant-based burger patty"),
            models.Product(fk_company_id=4, product_name="Protein Bar", description="High protein snack bar"),
        ]
        session.add_all(products)
        session.commit()

        # 5. Batch Product Ingredients (Base ingredients)
        print("🥄 Creating batch product ingredients...")
        batch_product_ingredients = [
            models.BatchProductIngredient(fk_company_id=1, name="Flour"),
            models.BatchProductIngredient(fk_company_id=1, name="Yeast"),
            models.BatchProductIngredient(fk_company_id=1, name="Lettuce"),
            models.BatchProductIngredient(fk_company_id=1, name="Tomatoes"),
            models.BatchProductIngredient(fk_company_id=2, name="Orange"),
            models.BatchProductIngredient(fk_company_id=3, name="Soy Protein"),
            models.BatchProductIngredient(fk_company_id=4, name="Whey Protein"),
        ]
        session.add_all(batch_product_ingredients)
        session.commit()

        # 6. Product Ingredients
        print("🍯 Creating product ingredients...")
        product_ingredients = [
            models.ProductIngredient(fk_company_id=1, fk_product_id=1, fk_batch_product_ingredient_id=1, 
                                   quantity=Decimal('500.00'), unit="grams"),
            models.ProductIngredient(fk_company_id=1, fk_product_id=1, fk_batch_product_ingredient_id=2, 
                                   quantity=Decimal('10.00'), unit="grams"),
            models.ProductIngredient(fk_company_id=1, fk_product_id=2, fk_batch_product_ingredient_id=3, 
                                   quantity=Decimal('100.00'), unit="grams"),
            models.ProductIngredient(fk_company_id=1, fk_product_id=2, fk_batch_product_ingredient_id=4, 
                                   quantity=Decimal('50.00'), unit="grams"),
            models.ProductIngredient(fk_company_id=2, fk_product_id=3, fk_batch_product_ingredient_id=5, 
                                   quantity=Decimal('200.00'), unit="grams"),
        ]
        session.add_all(product_ingredients)
        session.commit()

        # 7. Nutritional Facts
        print("📊 Creating nutritional facts...")
        nutritional_facts = [
            models.NutritionalFacts(fk_product_id=1, fk_company_id=1, calories=250.0, label="Per slice"),
            models.NutritionalFacts(fk_product_id=2, fk_company_id=1, calories=120.0, label="Per serving"),
            models.NutritionalFacts(fk_product_id=3, fk_company_id=2, calories=180.0, label="Per 250ml"),
            models.NutritionalFacts(fk_product_id=4, fk_company_id=3, calories=320.0, label="Per burger"),
            models.NutritionalFacts(fk_product_id=5, fk_company_id=4, calories=200.0, label="Per bar"),
        ]
        session.add_all(nutritional_facts)
        session.commit()

        # 8. Nutritional Facts Values
        print("🔢 Creating nutritional facts values...")
        nutritional_values = [
            # Organic Bread nutritional values
            models.NutritionalFactsValue(fk_nutritional_facts_id=1, fk_company_id=1, field="Protein", value=8.0, unit="g"),
            models.NutritionalFactsValue(fk_nutritional_facts_id=1, fk_company_id=1, field="Carbs", value=45.0, unit="g"),
            models.NutritionalFactsValue(fk_nutritional_facts_id=1, fk_company_id=1, field="Fat", value=3.0, unit="g"),
            models.NutritionalFactsValue(fk_nutritional_facts_id=1, fk_company_id=1, field="Fiber", value=6.0, unit="g"),
            # Fresh Salad nutritional values
            models.NutritionalFactsValue(fk_nutritional_facts_id=2, fk_company_id=1, field="Protein", value=5.0, unit="g"),
            models.NutritionalFactsValue(fk_nutritional_facts_id=2, fk_company_id=1, field="Carbs", value=15.0, unit="g"),
            models.NutritionalFactsValue(fk_nutritional_facts_id=2, fk_company_id=1, field="Fat", value=8.0, unit="g"),
            models.NutritionalFactsValue(fk_nutritional_facts_id=2, fk_company_id=1, field="Vitamin C", value=25.0, unit="mg"),
            # Fruit Juice nutritional values
            models.NutritionalFactsValue(fk_nutritional_facts_id=3, fk_company_id=2, field="Sugar", value=40.0, unit="g"),
            models.NutritionalFactsValue(fk_nutritional_facts_id=3, fk_company_id=2, field="Vitamin C", value=60.0, unit="mg"),
        ]
        session.add_all(nutritional_values)
        session.commit()

        # 9. QC Templates
        print("📋 Creating QC templates...")
        qc_templates = [
            models.QCTemplate(name="Bakery QC", fk_company_id=1, fk_created_by=1),
            models.QCTemplate(name="Salad QC", fk_company_id=1, fk_created_by=2),
            models.QCTemplate(name="Juice QC", fk_company_id=2, fk_created_by=3),
            models.QCTemplate(name="Burger QC", fk_company_id=3, fk_created_by=4),
            models.QCTemplate(name="Protein QC", fk_company_id=4, fk_created_by=5),
        ]
        session.add_all(qc_templates)
        session.commit()

        # 10. Quality Checks
        print("🔍 Creating quality checks...")
        quality_checks = [
            models.QualityCheck(fk_qc_template_id=1, field="Temperature", expected_value="25C", 
                              fk_created_by=1, fk_company_id=1),
            models.QualityCheck(fk_qc_template_id=1, field="Moisture", expected_value="5%", 
                              fk_created_by=1, fk_company_id=1),
            models.QualityCheck(fk_qc_template_id=1, field="Texture", expected_value="Soft", 
                              fk_created_by=1, fk_company_id=1),
            models.QualityCheck(fk_qc_template_id=2, field="Freshness", expected_value="High", 
                              fk_created_by=2, fk_company_id=1),
            models.QualityCheck(fk_qc_template_id=2, field="Color", expected_value="Vibrant", 
                              fk_created_by=2, fk_company_id=1),
            models.QualityCheck(fk_qc_template_id=3, field="Sugar Level", expected_value="8%", 
                              fk_created_by=3, fk_company_id=2),
            models.QualityCheck(fk_qc_template_id=3, field="Acidity", expected_value="pH 3.5", 
                              fk_created_by=3, fk_company_id=2),
            models.QualityCheck(fk_qc_template_id=4, field="Patty Weight", expected_value="120g", 
                              fk_created_by=4, fk_company_id=3),
            models.QualityCheck(fk_qc_template_id=5, field="Protein Content", expected_value="20g", 
                              fk_created_by=5, fk_company_id=4),
        ]
        session.add_all(quality_checks)
        session.commit()

        # 11. Team Members
        print("👷 Creating team members...")
        team_members = [
            models.TeamMember(employee_name="Alex Rodriguez", fk_company_id=1),
            models.TeamMember(employee_name="Maria Garcia", fk_company_id=1),
            models.TeamMember(employee_name="David Lee", fk_company_id=2),
            models.TeamMember(employee_name="Lisa Wang", fk_company_id=3),
            models.TeamMember(employee_name="James Miller", fk_company_id=4),
        ]
        session.add_all(team_members)
        session.commit()

        # 12. Batches
        print("📦 Creating batches...")
        batches = [
            models.Batch(
                fk_qc_template_id=1, status="Pending For QC", quantity=100.0, 
                fk_chef_id=1, shift="Morning", fk_location_id=1, fk_product_id=1, 
                note="First batch of organic bread", 
                production_date=today, production_time=time(8, 0), 
                expiry_date=today + timedelta(days=5), 
                batch_number="BATCH-001", fk_company_id=1, fk_created_by=1
            ),
            models.Batch(
                fk_qc_template_id=2, status="Ready To Transport", quantity=50.0, 
                fk_chef_id=2, shift="AfterNoon", fk_location_id=2, fk_product_id=2, 
                note="Fresh salad batch", 
                production_date=today, production_time=time(12, 0), 
                expiry_date=today + timedelta(days=3), 
                batch_number="BATCH-002", fk_company_id=1, fk_created_by=2
            ),
            models.Batch(
                fk_qc_template_id=3, status="In Transit", quantity=200.0, 
                fk_chef_id=3, shift="Night", fk_location_id=3, fk_product_id=3, 
                note="Orange juice batch", 
                production_date=today, production_time=time(21, 0), 
                expiry_date=today + timedelta(days=7), 
                batch_number="BATCH-003", fk_company_id=2, fk_created_by=3
            ),
            models.Batch(
                fk_qc_template_id=4, status="Issue Reported", quantity=120.0, 
                fk_chef_id=4, shift="Morning", fk_location_id=4, fk_product_id=4, 
                note="Vegan burger batch", 
                production_date=today, production_time=time(9, 0), 
                expiry_date=today + timedelta(days=5), 
                batch_number="BATCH-004", fk_company_id=3, fk_created_by=4
            ),
            models.Batch(
                fk_qc_template_id=5, status="Completed", quantity=300.0, 
                fk_chef_id=5, shift="AfterNoon", fk_location_id=5, fk_product_id=5, 
                note="Protein bar batch", 
                production_date=today, production_time=time(14, 0), 
                expiry_date=today + timedelta(days=12), 
                batch_number="BATCH-005", fk_company_id=4, fk_created_by=5
            ),
        ]
        session.add_all(batches)
        session.commit()

        # 13. Batch History
        print("📜 Creating batch history...")
        batch_histories = [
            models.BatchHistory(fk_batch_id=1, batch_number="BATCH-001", sequence_number=1, 
                              quantity=100.0, location="Central Kitchen"),
            models.BatchHistory(fk_batch_id=2, batch_number="BATCH-002", sequence_number=1, 
                              quantity=50.0, is_received=True, location="Warehouse A"),
            models.BatchHistory(fk_batch_id=3, batch_number="BATCH-003", sequence_number=1, 
                              quantity=200.0, location="Packing Unit"),
            models.BatchHistory(fk_batch_id=4, batch_number="BATCH-004", sequence_number=1, 
                              quantity=120.0, is_issue_reported=True, location="Distribution Center"),
        ]
        session.add_all(batch_histories)
        session.commit()

        # 14. Boxes
        print("📦 Creating boxes...")
        boxes = [
            models.Box(fk_batch_id=1, batch_number="BATCH-001", sequence_number=1, quantity=25.0, 
                      location="Central Kitchen"),
            models.Box(fk_batch_id=1, batch_number="BATCH-001", sequence_number=2, quantity=25.0, 
                      location="Central Kitchen"),
            models.Box(fk_batch_id=1, batch_number="BATCH-001", sequence_number=3, quantity=25.0, 
                      location="Central Kitchen"),
            models.Box(fk_batch_id=1, batch_number="BATCH-001", sequence_number=4, quantity=25.0, 
                      location="Central Kitchen"),
            models.Box(fk_batch_id=2, batch_number="BATCH-002", sequence_number=1, quantity=50.0, 
                      is_received=True, location="Warehouse A"),
            models.Box(fk_batch_id=3, batch_number="BATCH-003", sequence_number=1, quantity=100.0, 
                      location="Packing Unit"),
            models.Box(fk_batch_id=3, batch_number="BATCH-003", sequence_number=2, quantity=100.0, 
                      location="Packing Unit"),
            models.Box(fk_batch_id=4, batch_number="BATCH-004", sequence_number=1, quantity=120.0, 
                      is_issue_reported=True, location="Distribution Center"),
        ]
        session.add_all(boxes)
        session.commit()

        # 15. Box Events
        print("📋 Creating box events...")
        box_events = [
            models.BoxEvent(fk_box_id=1, event_type="created", description="Box 1 created for bread batch", 
                          fk_created_by=1, fk_company_id=1, quantity=25.0),
            models.BoxEvent(fk_box_id=2, event_type="transported", description="Box 2 transported to warehouse", 
                          fk_created_by=1, fk_company_id=1, quantity=25.0),
            models.BoxEvent(fk_box_id=3, event_type="created", description="Box 3 created for bread batch", 
                          fk_created_by=1, fk_company_id=1, quantity=25.0),
            models.BoxEvent(fk_box_id=4, event_type="transported", description="Box 4 ready for transport", 
                          fk_created_by=1, fk_company_id=1, quantity=25.0),
            models.BoxEvent(fk_box_id=5, event_type="shop_received", description="Salad box received at shop", 
                          fk_created_by=2, fk_company_id=1, quantity=50.0),
            models.BoxEvent(fk_box_id=6, event_type="transported", description="Juice box 1 in transit", 
                          fk_created_by=3, fk_company_id=2, quantity=100.0),
            models.BoxEvent(fk_box_id=7, event_type="transported", description="Juice box 2 in transit", 
                          fk_created_by=3, fk_company_id=2, quantity=100.0),
            models.BoxEvent(fk_box_id=8, event_type="issue_reported", description="Quality issue with burger patty", 
                          fk_created_by=4, fk_company_id=3, quantity=120.0),
        ]
        session.add_all(box_events)
        session.commit()

        # 16. Batch Issues
        print("⚠️ Creating batch issues...")
        batch_issues = [
            models.BatchIssue(fk_batch_id=1, issue_type="Other", description="Packaging seal issue", 
                            action_taken="Not For Sale", fk_reported_by=1, fk_company_id=1),
            models.BatchIssue(fk_batch_id=4, issue_type="Defect With Item", description="Burger patty undercooked", 
                            action_taken="Returned", fk_reported_by=4, fk_company_id=3),
            models.BatchIssue(fk_batch_id=3, issue_type="Other", description="Transport delay", 
                            action_taken="Callback", fk_reported_by=3, fk_company_id=2),
        ]
        session.add_all(batch_issues)
        session.commit()

        # 17. Critical Findings
        print("🚨 Creating critical findings...")
        critical_findings = [
            models.CriticalFinding(fk_batch_id=4, title="Temperature Violation", 
                                 description="Burger storage temperature exceeded safe limits", 
                                 quantity=120.0, fk_created_by=4, status="Critical", fk_company_id=3),
            models.CriticalFinding(fk_batch_id=1, title="Moisture Content High", 
                                 description="Bread moisture content above acceptable range", 
                                 quantity=10.0, fk_created_by=1, status="Medium", fk_company_id=1),
        ]
        session.add_all(critical_findings)
        session.commit()

        # 18. Batch Ingredients
        print("🥘 Creating batch ingredients...")
        batch_ingredients = [
            models.BatchIngredient(fk_batch_id=1, fk_product_ingredient_id=1, fk_company_id=1, value="500g"),
            models.BatchIngredient(fk_batch_id=1, fk_product_ingredient_id=2, fk_company_id=1, value="10g"),
            models.BatchIngredient(fk_batch_id=2, fk_product_ingredient_id=3, fk_company_id=1, value="100g"),
            models.BatchIngredient(fk_batch_id=2, fk_product_ingredient_id=4, fk_company_id=1, value="50g"),
            models.BatchIngredient(fk_batch_id=3, fk_product_ingredient_id=5, fk_company_id=2, value="200g"),
        ]
        session.add_all(batch_ingredients)
        session.commit()

        # 19. Batch Teams
        print("👥 Creating batch teams...")
        batch_teams = [
            models.BatchTeam(team_member_id=1, fk_batch_id=1),
            models.BatchTeam(team_member_id=2, fk_batch_id=1),
            models.BatchTeam(team_member_id=2, fk_batch_id=2),
            models.BatchTeam(team_member_id=3, fk_batch_id=3),
            models.BatchTeam(team_member_id=4, fk_batch_id=4),
            models.BatchTeam(team_member_id=5, fk_batch_id=5),
        ]
        session.add_all(batch_teams)
        session.commit()

        # 20. Batch Quality Managers
        print("👨‍🔬 Creating batch quality managers...")
        batch_quality_managers = [
            models.BatchQualityManager(fk_company_id=1, fk_batch_id=1, fk_user_id=2, 
                                     description="Primary QC for bread batch"),
            models.BatchQualityManager(fk_company_id=1, fk_batch_id=2, fk_user_id=2, 
                                     description="Quality oversight for salad production"),
            models.BatchQualityManager(fk_company_id=2, fk_batch_id=3, fk_user_id=3, 
                                     description="Juice quality management"),
            models.BatchQualityManager(fk_company_id=3, fk_batch_id=4, fk_user_id=4, 
                                     description="Burger quality inspection"),
        ]
        session.add_all(batch_quality_managers)
        session.commit()

        # 21. Chef Check Values
        print("👨‍🍳 Creating chef check values...")
        chef_check_values = [
            models.ChefCheckValue(fk_batch_id=1, fk_check_id=1, fk_chef_id=1, value="24C"),
            models.ChefCheckValue(fk_batch_id=1, fk_check_id=2, fk_chef_id=1, value="4.5%"),
            models.ChefCheckValue(fk_batch_id=1, fk_check_id=3, fk_chef_id=1, value="Soft"),
            models.ChefCheckValue(fk_batch_id=2, fk_check_id=4, fk_chef_id=2, value="High", 
                                custom_check="Leaves are crisp"),
            models.ChefCheckValue(fk_batch_id=2, fk_check_id=5, fk_chef_id=2, value="Vibrant"),
            models.ChefCheckValue(fk_batch_id=3, fk_check_id=6, fk_chef_id=3, value="7.8%"),
            models.ChefCheckValue(fk_batch_id=4, fk_check_id=8, fk_chef_id=4, value="118g"),
        ]
        session.add_all(chef_check_values)
        session.commit()

        # 22. QC Check Values
        print("🔍 Creating QC check values...")
        qc_check_values = [
            models.QCCheckValue(fk_batch_id=1, fk_check_id=1, fk_qc_user_id=2, value="25C", 
                              custom_check="Temperature within acceptable range"),
            models.QCCheckValue(fk_batch_id=1, fk_check_id=2, fk_qc_user_id=2, value="5.2%", 
                              custom_check="Slightly above expected but acceptable"),
            models.QCCheckValue(fk_batch_id=2, fk_check_id=4, fk_qc_user_id=2, value="High"),
            models.QCCheckValue(fk_batch_id=3, fk_check_id=6, fk_qc_user_id=3, value="8.1%", 
                              custom_check="Sugar content slightly high"),
            models.QCCheckValue(fk_batch_id=4, fk_check_id=8, fk_qc_user_id=4, value="115g", 
                              custom_check="Weight below expected - quality concern"),
        ]
        session.add_all(qc_check_values)
        session.commit()

        print("✅ Sample data inserted successfully!")
        print(f"📊 Created:")
        print(f"   - {len(companies)} Companies")
        print(f"   - {len(users)} Users")
        print(f"   - {len(locations)} Locations")
        print(f"   - {len(products)} Products")
        print(f"   - {len(batch_product_ingredients)} Batch Product Ingredients")
        print(f"   - {len(product_ingredients)} Product Ingredients")
        print(f"   - {len(nutritional_facts)} Nutritional Facts")
        print(f"   - {len(nutritional_values)} Nutritional Values")
        print(f"   - {len(qc_templates)} QC Templates")
        print(f"   - {len(quality_checks)} Quality Checks")
        print(f"   - {len(team_members)} Team Members")
        print(f"   - {len(batches)} Batches")
        print(f"   - {len(batch_histories)} Batch History Records")
        print(f"   - {len(boxes)} Boxes")
        print(f"   - {len(box_events)} Box Events")
        print(f"   - {len(batch_issues)} Batch Issues")
        print(f"   - {len(critical_findings)} Critical Findings")
        print(f"   - {len(batch_ingredients)} Batch Ingredients")
        print(f"   - {len(batch_teams)} Batch Team Assignments")
        print(f"   - {len(batch_quality_managers)} Batch Quality Managers")
        print(f"   - {len(chef_check_values)} Chef Check Values")
        print(f"   - {len(qc_check_values)} QC Check Values")

    except Exception as e:
        print(f"❌ Error occurred: {str(e)}")
        session.rollback()
        raise
    finally:
        session.close()

if __name__ == "__main__":
    reset_db_postgresql()
    reset_db_manual()
    seed()