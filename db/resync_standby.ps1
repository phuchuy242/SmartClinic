# Re-sync smartclinic-db-2 back into Hot Standby Replication after a failover demo
Set-Location $PSScriptRoot\..
docker compose stop smartclinic-db-2
docker compose rm -f smartclinic-db-2
docker volume rm smartclinic_postgres_data_2
docker compose up -d smartclinic-db-2
Write-Host "smartclinic-db-2 is re-synced as Hot Standby Replica of smartclinic-db-1!"
