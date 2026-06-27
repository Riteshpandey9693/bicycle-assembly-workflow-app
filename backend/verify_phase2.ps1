$ErrorActionPreference = 'Stop'

$backendDir = 'C:\Users\DELL\Desktop\bicycle-workflow-app\backend'
$pgBin = 'C:\Program Files\PostgreSQL\16\bin'
$pgData = 'C:\Program Files\PostgreSQL\16\data'
$database = 'bicycle_workflow_db'
$user = 'postgres'
$password = 'postgres'

$env:Path += ';' + $pgBin
$env:PGPASSWORD = $password

Write-Host "================ Phase 2 Verification ================" -ForegroundColor Cyan

Write-Host "\n[1/8] Checking PostgreSQL status..." -ForegroundColor Yellow
try {
    pg_ctl status -D $pgData
} catch {
    Write-Host "PostgreSQL is not running or not reachable." -ForegroundColor Red
    throw
}

Write-Host "\n[2/8] Checking whether database exists..." -ForegroundColor Yellow
$dbExists = psql -U $user -h localhost -Atqc "SELECT 1 FROM pg_database WHERE datname = '$database'"
if ($dbExists -ne '1') {
    Write-Host "Database '$database' not found. Creating it..." -ForegroundColor Yellow
    psql -U $user -h localhost -c "CREATE DATABASE $database;"
} else {
    Write-Host "Database '$database' exists." -ForegroundColor Green
}

Write-Host "\n[3/8] Checking Alembic current revision..." -ForegroundColor Yellow
Set-Location $backendDir
.\venv\Scripts\python.exe -m alembic current

Write-Host "\n[4/8] Checking migrated tables..." -ForegroundColor Yellow
psql -U $user -h localhost -d $database -c "\dt"

Write-Host "\n[5/8] Verifying SQLAlchemy connection..." -ForegroundColor Yellow
.\venv\Scripts\python.exe -c "from app.database import SessionLocal; from sqlalchemy import text; session=SessionLocal(); print('SQLAlchemy_OK', session.execute(text('select 1')).scalar()); session.close()"

Write-Host "\n[6/8] Verifying ORM insert/read/delete..." -ForegroundColor Yellow
.\venv\Scripts\python.exe -c "from app.database import SessionLocal; from app.models.user import User; session=SessionLocal(); user=User(email='verify@example.com', hashed_password='test'); session.add(user); session.commit(); fetched=session.query(User).filter(User.email=='verify@example.com').first(); print('ORM_OK', fetched.email); session.delete(fetched); session.commit(); session.close()"

Write-Host "\n[7/8] Verifying the API endpoint..." -ForegroundColor Yellow
$apiResponse = Invoke-RestMethod -Uri 'http://127.0.0.1:8000/' -Method Get
Write-Host "API response: $apiResponse"

Write-Host "\n[8/8] Running smoke tests..." -ForegroundColor Yellow
.\venv\Scripts\python.exe -m unittest tests.test_phase12_smoke

Write-Host "\n================ Phase 2 verification complete ================" -ForegroundColor Green
