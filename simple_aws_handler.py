import json
import logging
import os
import random
from datetime import datetime
import urllib3
import boto3

logger = logging.getLogger()
logger.setLevel(logging.INFO)

def send_telegram_message(message):
    """Send message via Telegram Bot API"""
    bot_token = os.environ['TELEGRAM_BOT_TOKEN']
    chat_id = os.environ['CHAT_ID']
    
    http = urllib3.PoolManager()
    url = f"https://api.telegram.org/bot{bot_token}/sendMessage"
    
    data = {
        'chat_id': chat_id,
        'text': message,
        'parse_mode': 'Markdown'
    }
    
    response = http.request('POST', url, fields=data)
    
    if response.status == 200:
        logger.info("Message sent successfully to Telegram")
        return True
    else:
        logger.error(f"Failed to send message: {response.status}")
        return False

def get_data_engineering_lesson():
    """Generate a data engineering lesson from large pool"""
    lessons = [
        """🚀 **Data Pipeline Magic** 🚀

Data pipelines are like assembly lines for your data! They automatically move and transform information from source to destination.

**Real Example**: Netflix uses pipelines to process 15+ billion events daily - from what you watch to recommendations you see next!

**Pro Tip**: Always include data validation checks in your pipelines. Better to catch bad data early than debug mysterious issues later.

Think of it as quality control for your data factory! 🏭""",

        """⚡ **Apache Kafka: The Data Highway** ⚡ 

Kafka is like a super-fast highway system for your data messages. It can handle millions of messages per second!

**Real Example**: LinkedIn processes 7 trillion messages daily through Kafka - every like, share, and connection flows through it!

**Pro Tip**: Use topic partitions wisely. More partitions = better parallelism, but don't go crazy - start with your expected consumer count.

It's the nervous system of modern data architecture! 🧠""",

        """🏗️ **ETL vs ELT: The Great Debate** 🏗️

ETL (Extract-Transform-Load) transforms data before storage. ELT (Extract-Load-Transform) loads first, transforms later.

**Real Example**: Snowflake popularized ELT because cloud storage is cheap and compute scales on-demand!

**Pro Tip**: Use ETL for sensitive data that needs cleaning. Use ELT when you have powerful cloud data warehouses.

Modern data teams often use both - pick the right tool for the job! ⚖️""",

        """📊 **Data Quality: Your Silent Guardian** 📊

Data quality checks are like spell-checkers for your data. They catch errors before they become expensive mistakes.

**Real Example**: A single bad record crashed Spotify's recommendation system for 2 hours. Cost? $500K in lost engagement!

**Pro Tip**: Implement the 5 pillars: Accuracy, Completeness, Consistency, Timeliness, and Validity.

Good data quality is invisible when it works, obvious when it doesn't! 🛡️""",

        """🔄 **Stream Processing: Real-Time Magic** 🔄

Stream processing analyzes data as it flows, not after it's stored. Think real-time insights!

**Real Example**: Uber uses stream processing to surge-price rides in real-time based on demand patterns!

**Pro Tip**: Design for "exactly-once" processing when possible. It's harder but prevents duplicate charges or missed events.

The future is real-time - batch processing is so yesterday! ⏰""",

        """🛠️ **Apache Airflow: The Workflow King** 🛠️

Airflow orchestrates complex data workflows with DAGs (Directed Acyclic Graphs). It's like a smart calendar for your data tasks!

**Real Example**: Airbnb uses Airflow to coordinate 10,000+ daily data jobs - from cleaning to ML model training!

**Pro Tip**: Use XComs sparingly. They're great for small metadata, terrible for large datasets. Pass file paths, not files!

Schedule everything, monitor everything, fail gracefully! 📅""",

        """💾 **Data Lakes vs Data Warehouses** 💾

Data Lakes store raw data in native format. Data Warehouses store structured, processed data. Both have their place!

**Real Example**: Amazon has both - S3 data lake for raw files, Redshift warehouse for analytics!

**Pro Tip**: Start with a warehouse for known use cases, add a lake for experimentation and ML. Don't build a data swamp!

Structure when you know, flexibility when you don't! 🏞️""",

        """🔍 **Apache Spark: The Speed Demon** 🔍

Spark processes big data 100x faster than Hadoop MapReduce by keeping data in memory between operations!

**Real Example**: Pinterest processes 150TB daily with Spark to power their recommendation engine!

**Pro Tip**: Use DataFrames over RDDs. They're optimized, easier to debug, and work across languages (Python, Scala, SQL).

When your data doesn't fit in pandas, Spark is your friend! ⚡""",

        """📈 **Data Warehousing 101** 📈

Modern data warehouses are cloud-native, auto-scaling, and separate compute from storage. Game changer!

**Real Example**: Snowflake can scale from 0 to 1000 compute nodes in seconds during Black Friday traffic!

**Pro Tip**: Design fact and dimension tables. Star schema still rules for analytics performance.

Think queries first, storage second! 🌟""",

        """🔐 **Data Security & Privacy** 🔐

Data breaches cost $4.45M on average. Encrypt everything, anonymize PII, and implement proper access controls!

**Real Example**: GDPR fines reach €1.2B. Companies now hire Chief Data Officers just for compliance!

**Pro Tip**: Use column-level encryption for sensitive data. Hash PII before storing. Audit everything.

Privacy by design, not by accident! 🛡️""",

        """🤖 **ML in Production Data Pipelines** 🤖

MLOps bridges the gap between data science experiments and production systems. It's DevOps for machine learning!

**Real Example**: Netflix's recommendation system retrains models every 4 hours using fresh user interaction data!

**Pro Tip**: Version your datasets like code. Use feature stores to avoid training-serving skew.

Models are only as good as the data that feeds them! 🎯""",

        """📡 **Real-Time Data Streaming** 📡

Modern apps need real-time insights. Stream processing handles data as it arrives, not hours later!

**Real Example**: Credit card fraud detection must happen in milliseconds, not batch jobs overnight!

**Pro Tip**: Use windowing functions for aggregations. Tumbling windows for counts, sliding windows for averages.

Speed matters - every millisecond counts in real-time! ⏱️""",

        """🧮 **SQL Optimization Secrets** 🧮

Even in the big data era, SQL performance matters. Bad queries can kill your warehouse budget!

**Real Example**: A missing WHERE clause cost one company $50K in Snowflake credits in 24 hours!

**Pro Tip**: Use EXPLAIN PLAN religiously. Avoid SELECT *, filter early, and partition your tables properly.

Good SQL is like good wine - it gets better with age! 🍷""",

        """🔄 **Change Data Capture (CDC)** 🔄

CDC captures database changes in real-time without impacting production systems. It's like having database X-ray vision!

**Real Example**: Shopify uses CDC to sync millions of product updates between systems instantly!

**Pro Tip**: Use log-based CDC over trigger-based. It's less intrusive and captures schema changes too.

Track every change, miss nothing important! 👀""",

        """📊 **Dimensional Modeling** 📊

Ralph Kimball's dimensional modeling turns messy business data into clean, queryable star schemas!

**Real Example**: Walmart's data warehouse uses dimensional models to analyze 1M+ transactions per hour!

**Pro Tip**: Keep dimensions slowly changing (SCD Type 2). Business users love historical context.

Think business first, technology second! 💼""",

        """🏢 **Data Mesh Architecture** 🏢

Data Mesh treats data as a product, owned by domain teams. It's microservices for data architecture!

**Real Example**: Zalando restructured their data org using mesh principles - 10x faster feature delivery!

**Pro Tip**: Start with clear data contracts between teams. Self-serve infrastructure is key.

Decentralize ownership, standardize interfaces! 🕸️""",

        """⚙️ **Infrastructure as Code for Data** ⚙️

Terraform and CloudFormation let you version control your entire data infrastructure. No more manual clicking!

**Real Example**: Spotify deploys 200+ data pipeline changes daily using GitOps workflows!

**Pro Tip**: Use separate state files per environment. Test infrastructure changes in dev first.

If it's not in Git, it doesn't exist! 📝""",

        """🔍 **Data Observability** 🔍

Data observability is like APM for your data pipelines. Monitor freshness, quality, and lineage automatically!

**Real Example**: Uber's data observability caught a pricing algorithm bug that would've cost millions!

**Pro Tip**: Set up alerts for data freshness, not just system uptime. Stale data is often worse than no data.

You can't manage what you can't measure! 📊""",

        """💰 **Cloud Cost Optimization** 💰

Cloud data costs can spiral quickly. A few simple optimizations can save 50-80% of your bill!

**Real Example**: Dropbox saved $74M by moving hot storage from AWS to their own infrastructure!

**Pro Tip**: Use lifecycle policies to move old data to cheaper storage. Archive logs after 90 days.

Every GB counts when you're at petabyte scale! 💸""",

        """🔄 **Idempotency in Data Pipelines** 🔄

Idempotent operations produce the same result regardless of how many times they run. Essential for reliable data systems!

**Real Example**: Stripe's payment data pipeline can safely replay months of transactions without duplicates!

**Pro Tip**: Use upsert operations and unique keys. Design for retries from day one.

Run it once, run it a thousand times - same result! 🔁"""
    ]
    
    return random.choice(lessons)

def save_lesson_to_dynamodb(lesson_content):
    """Save lesson to DynamoDB"""
    try:
        dynamodb = boto3.resource('dynamodb')
        table = dynamodb.Table('data-engineer-lessons')
        
        item = {
            'lesson_id': f"lesson_{int(datetime.now().timestamp())}",
            'content': lesson_content,
            'sent_at': datetime.now().isoformat(),
            'ttl': int(datetime.now().timestamp()) + (365 * 24 * 60 * 60)  # 1 year TTL
        }
        
        table.put_item(Item=item)
        logger.info(f"Lesson saved to DynamoDB: {item['lesson_id']}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to save lesson to DynamoDB: {e}")
        return False

def schedule_next_lesson():
    """Schedule the next lesson using CloudWatch Events"""
    try:
        import random
        from datetime import datetime, timedelta
        
        # Frequent scheduling: random interval between 4-12 hours (2-6 lessons per day)
        hours_until_next = random.uniform(4, 12)
        next_time = datetime.now() + timedelta(hours=hours_until_next)
        
        events_client = boto3.client('events')
        
        # Remove existing rule
        try:
            events_client.remove_targets(Rule='data-engineer-lesson-scheduler', Ids=['1'])
            events_client.delete_rule(Name='data-engineer-lesson-scheduler')
        except:
            pass  # Rule might not exist
        
        # Create new rule
        cron_expression = f"cron({next_time.minute} {next_time.hour} {next_time.day} {next_time.month} ? {next_time.year})"
        
        events_client.put_rule(
            Name='data-engineer-lesson-scheduler',
            ScheduleExpression=cron_expression,
            Description='Trigger for data engineering lesson bot',
            State='ENABLED'
        )
        
        # Add Lambda target
        account_id = boto3.client('sts').get_caller_identity()['Account']
        region = boto3.Session().region_name
        lambda_arn = f"arn:aws:lambda:{region}:{account_id}:function:data-engineer-bot"
        
        events_client.put_targets(
            Rule='data-engineer-lesson-scheduler',
            Targets=[{'Id': '1', 'Arn': lambda_arn}]
        )
        
        logger.info(f"Next lesson scheduled for: {next_time}")
        return True
        
    except Exception as e:
        logger.error(f"Failed to schedule next lesson: {e}")
        return False

def lambda_handler(event, context):
    """AWS Lambda entry point"""
    
    try:
        logger.info("Data Engineering Bot triggered")
        
        # Generate lesson
        lesson = get_data_engineering_lesson()
        logger.info("Lesson generated")
        
        # Send to Telegram
        if send_telegram_message(lesson):
            logger.info("Lesson sent successfully")
            
            # Save to database
            save_lesson_to_dynamodb(lesson)
            
            # Schedule next lesson
            schedule_next_lesson()
            
            return {
                'statusCode': 200,
                'body': json.dumps({
                    'message': 'Lesson sent successfully',
                    'timestamp': datetime.now().isoformat()
                })
            }
        else:
            raise Exception("Failed to send Telegram message")
            
    except Exception as e:
        logger.error(f"Lambda handler error: {e}")
        return {
            'statusCode': 500,
            'body': json.dumps({
                'error': str(e),
                'timestamp': datetime.now().isoformat()
            })
        }