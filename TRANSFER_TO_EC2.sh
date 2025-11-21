#!/bin/bash
# Quick script to transfer all files to EC2
# Usage: ./TRANSFER_TO_EC2.sh your-key.pem your-ec2-ip

if [ $# -ne 2 ]; then
    echo "Usage: $0 <path-to-pem-file> <ec2-ip-address>"
    echo "Example: $0 ~/my-key.pem 54.123.45.67"
    exit 1
fi

PEM_FILE=$1
EC2_IP=$2

echo "Transferring files to EC2..."
echo "PEM file: $PEM_FILE"
echo "EC2 IP: $EC2_IP"
echo ""

# Create directory on EC2
ssh -i "$PEM_FILE" ubuntu@"$EC2_IP" "mkdir -p ~/newcraft-scraper"

# Transfer files
scp -i "$PEM_FILE" -r \
    setup_ec2.sh \
    daily_scraper_ec2.py \
    scheduler_ec2.py \
    test_daily_scraper_ec2.py \
    requirements.txt \
    .env.example \
    login_and_save_cookies_.py \
    scrape_products_with_cookies.py \
    upload_to_supabase.py \
    attached_assets/ \
    *.md \
    *.txt \
    ubuntu@"$EC2_IP":~/newcraft-scraper/

echo ""
echo "✓ Files transferred successfully!"
echo ""
echo "Next steps:"
echo "1. SSH into EC2:"
echo "   ssh -i $PEM_FILE ubuntu@$EC2_IP"
echo ""
echo "2. Run setup:"
echo "   cd newcraft-scraper && ./setup_ec2.sh"
echo ""
echo "3. Enable automation:"
echo "   sudo systemctl enable newcraft-scheduler"
echo "   sudo systemctl start newcraft-scheduler"

