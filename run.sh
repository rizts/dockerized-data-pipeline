#!/bin/bash

# Configuration
ENV_FILE=".env"
ENV_EXAMPLE=".env.example"

# Colors for output
GREEN='\033[0;32m'
YELLOW='\033[1;33m'
RED='\033[0;31m'
NC='\033[0m' # No Color

echo -e "${GREEN}Starting Accumen Data Pipeline setup...${NC}"

# 1. Ensure .env exists
if [ ! -f "$ENV_FILE" ]; then
    echo -e "${YELLOW}Creating $ENV_FILE from $ENV_EXAMPLE...${NC}"
    cp "$ENV_EXAMPLE" "$ENV_FILE"
fi

# Function to check if a port is in use
is_port_in_use() {
    lsof -i :"$1" >/dev/null 2>&1 || \
    netstat -tuln | grep ":$1 " >/dev/null 2>&1 || \
    ss -tuln | grep ":$1 " >/dev/null 2>&1
}

# Function to find and update port in .env
resolve_port_conflict() {
    local port_var=$1
    local default_port=$2
    local current_port=$(grep "^$port_var=" "$ENV_FILE" | cut -d'=' -f2)
    
    if [ -z "$current_port" ]; then
        current_port=$default_port
    fi

    local new_port=$current_port
    while is_port_in_use "$new_port"; do
        echo -e "${YELLOW}Port $new_port is already in use.${NC}"
        new_port=$((new_port + 1))
    done

    if [ "$new_port" != "$current_port" ]; then
        echo -e "${GREEN}Automatically switched $port_var to $new_port${NC}"
        # Update the port in .env
        if grep -q "^$port_var=" "$ENV_FILE"; then
            sed -i "s/^$port_var=.*/$port_var=$new_port/" "$ENV_FILE"
        else
            echo "$port_var=$new_port" >> "$ENV_FILE"
        fi
    fi
}

# 2. Check and resolve port conflicts
echo -e "${GREEN}Checking for port conflicts...${NC}"
resolve_port_conflict "DB_PORT" 5432
resolve_port_conflict "MOCK_SERVER_PORT" 5000
resolve_port_conflict "PIPELINE_SERVICE_PORT" 8000

# 3. Run Docker Compose
echo -e "${GREEN}Running docker compose...${NC}"
docker compose up --build -d

if [ $? -eq 0 ]; then
    echo -e "${GREEN}Services started successfully!${NC}"
    DB_PORT=$(grep "^DB_PORT=" "$ENV_FILE" | cut -d'=' -f2)
    MOCK_PORT=$(grep "^MOCK_SERVER_PORT=" "$ENV_FILE" | cut -d'=' -f2)
    PIPELINE_PORT=$(grep "^PIPELINE_SERVICE_PORT=" "$ENV_FILE" | cut -d'=' -f2)
    
    echo -e "Access points:"
    echo -e "- Database (Host): localhost:${DB_PORT:-5432}"
    echo -e "- Mock Server: http://localhost:${MOCK_PORT:-5000}"
    echo -e "- Pipeline Service: http://localhost:${PIPELINE_PORT:-8000}"
else
    echo -e "${RED}Failed to start services. Please check the logs above.${NC}"
    exit 1
fi
