import json
import logging

logger = logging.getLogger("messaging")

# Try to import confluent_kafka, fallback to Mock if not available
try:
    from confluent_kafka import Producer as KafkaProducer
    KAFKA_AVAILABLE = True
except ImportError:
    KAFKA_AVAILABLE = False

class BaseProducer:
    def __init__(self, topic: str):
        self.topic = topic
        self.producer = None
        
        if KAFKA_AVAILABLE:
            try:
                # We can configure Kafka from settings if desired,
                # here we read from environment or config.json
                # default fallback if broker is not running
                self.producer = KafkaProducer({'bootstrap.servers': 'localhost:9092'})
                logger.info(f"Kafka: Initialized producer for topic '{self.topic}'")
            except Exception as e:
                logger.warning(f"Kafka: Failed to connect to broker ({e}). Fallback to Console Mock.")
                self.producer = None

    def send(self, key: str, event_data: dict) -> None:
        payload = json.dumps(event_data)
        if self.producer:
            try:
                self.producer.produce(
                    topic=self.topic,
                    key=key.encode('utf-8') if key else None,
                    value=payload.encode('utf-8')
                )
                self.producer.flush(timeout=0.5)
                logger.info(f"Kafka: Message sent to topic '{self.topic}': {key}")
            except Exception as e:
                logger.error(f"Kafka: Error producing message to '{self.topic}': {e}")
        else:
            # Fallback mock logging
            logger.info(f"[MOCK KAFKA PRODUCER] [{self.topic}] Key: {key} | Value: {payload}")
