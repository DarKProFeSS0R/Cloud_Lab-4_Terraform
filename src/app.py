import json
import boto3
import time
import os
from datetime import datetime, timedelta

# Ініціалізація клієнта CloudWatch
cloudwatch = boto3.client('cloudwatch')

def handler(event, context):
    start_time = time.time()
    
    # Надійна перевірка шляху для HTTP API v2 та REST API
    raw_path = event.get("rawPath") or event.get("path") or "/"
    # Очищаємо шлях від зайвих слешів для точного порівняння
    path = raw_path.strip("/")
    
    try:
        # ВАРІАНТ 6: Ендпоінт для отримання агрегованої статистики 
        if path == "stats":
            end_time = datetime.utcnow()
            start_time_stats = end_time - timedelta(hours=24)
            
            # Запит метрик з CloudWatch за останні 24 години
            stats = cloudwatch.get_metric_statistics(
                Namespace='CustomAnalytics',
                MetricName='latency_ms',
                StartTime=start_time_stats,
                EndTime=end_time,
                Period=86400, # Агрегація за 24 години (у секундах)
                Statistics=['Average', 'SampleCount']
            )
            
            # Перевірка наявності даних
            if stats['Datapoints']:
                avg_latency = stats['Datapoints'][0]['Average']
                total_reqs = stats['Datapoints'][0]['SampleCount']
            else:
                avg_latency = 0
                total_reqs = 0
            
            return {
                "statusCode": 200,
                "headers": {"Content-Type": "application/json"},
                "body": json.dumps({
                    "avg_latency_ms": round(avg_latency, 2),
                    "total": int(total_reqs)
                })
            }

        # ЛОГІКА ДЛЯ ВСІХ ІНШИХ ЗАПИТІВ (Генерація метрик) 
        # Штучна затримка 100мс, щоб латентність не була 0
        time.sleep(0.1) 
        
        execution_time = int((time.time() - start_time) * 1000)
        status_code = 200

        # Запис кастомних метрик у CloudWatch 
        cloudwatch.put_metric_data(
            Namespace='CustomAnalytics',
            MetricData=[
                {
                    'MetricName': 'latency_ms',
                    'Value': execution_time,
                    'Unit': 'Milliseconds'
                },
                {
                    'MetricName': 'status_code',
                    'Value': status_code,
                    'Unit': 'None'
                }
            ]
        )
        
        return {
            "statusCode": status_code,
            "headers": {"Content-Type": "application/json"},
            "body": json.dumps({
                "message": "Metric recorded",
                "latency": execution_time,
                "path_received": raw_path
            })
        }

    except Exception as e:
        print(f"Error occurred: {str(e)}") [cite: 290]
        return {
            "statusCode": 500,
            "body": json.dumps({"message": "Internal Server Error", "error": str(e)})
        }