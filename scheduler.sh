#!/bin/bash
# Scheduler script for daily scraping at 5 PM AEST
# This runs continuously and checks the time to trigger the daily scraper

SCHEDULE_HOUR=17  # 5 PM
SCHEDULE_MINUTE=0

echo "====================================================================="
echo "Newcraft Daily Scraper Scheduler"
echo "Scheduled to run daily at 17:00 AEST (5:00 PM AEST)"
echo "====================================================================="
echo ""

# Track last run date to prevent duplicate runs
LAST_RUN_DATE=""

while true; do
    # Get current time in AEST
    CURRENT_TIME=$(TZ=Australia/Sydney date '+%Y-%m-%d %H:%M')
    CURRENT_DATE=$(TZ=Australia/Sydney date '+%Y-%m-%d')
    CURRENT_HOUR=$(TZ=Australia/Sydney date '+%H')
    CURRENT_MINUTE=$(TZ=Australia/Sydney date '+%M')
    
    # Check if it's time to run (17:00 AEST) and hasn't run today
    if [ "$CURRENT_HOUR" -eq "$SCHEDULE_HOUR" ] && \
       [ "$CURRENT_MINUTE" -eq "$SCHEDULE_MINUTE" ] && \
       [ "$LAST_RUN_DATE" != "$CURRENT_DATE" ]; then
        
        echo ""
        echo "[$CURRENT_TIME AEST] ⏰ Scheduled time reached - Starting daily scrape"
        echo "=================================================================="
        
        # Run the daily scraper
        python daily_scraper.py
        EXIT_CODE=$?
        
        # Update last run date
        LAST_RUN_DATE=$CURRENT_DATE
        
        if [ $EXIT_CODE -eq 0 ]; then
            echo "[$CURRENT_TIME AEST] ✓ Daily scrape completed successfully"
        else
            echo "[$CURRENT_TIME AEST] ✗ Daily scrape failed with exit code $EXIT_CODE"
        fi
        
        echo "Next scheduled run: $(TZ=Australia/Sydney date -d 'tomorrow 17:00' '+%Y-%m-%d %H:%M AEST')"
        echo ""
    fi
    
    # Display status every hour
    if [ "$CURRENT_MINUTE" -eq "0" ]; then
        HOURS_UNTIL=$((17 - CURRENT_HOUR))
        if [ $HOURS_UNTIL -lt 0 ]; then
            HOURS_UNTIL=$((24 + HOURS_UNTIL))
        fi
        
        if [ "$LAST_RUN_DATE" = "$CURRENT_DATE" ]; then
            echo "[$CURRENT_TIME AEST] Status: Already ran today. Next run in ~$HOURS_UNTIL hours"
        else
            echo "[$CURRENT_TIME AEST] Status: Waiting. Next run in ~$HOURS_UNTIL hours"
        fi
    fi
    
    # Sleep for 60 seconds before checking again
    sleep 60
done
