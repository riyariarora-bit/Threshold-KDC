from storage.database import get_supabase

supabase = get_supabase()

tables = [
    "controllers",
    "key_metadata",
    "share_assignments",
    "audit_logs"
]

for table in tables:
    response = supabase.table(table).select("*").execute()
    print(f"\n{table}:")
    print(response.data)