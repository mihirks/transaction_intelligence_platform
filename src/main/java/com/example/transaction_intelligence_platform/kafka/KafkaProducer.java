package com.example.transaction_intelligence_platform.kafka;
import org.springframework.kafka.core.KafkaTemplate;
import org.springframework.stereotype.Service;

import com.example.transaction_intelligence_platform.dto.TransactionRequest;

// This is used for Producing Kafka from data recieved from frontend react
// Used in FraudController to produce kafka data to consumers
@Service
public class KafkaProducer {

    private KafkaTemplate<String, TransactionRequest> kafkaTemplate;
    private static final String TOPIC = "txn-topic";

    public KafkaProducer(KafkaTemplate<String, TransactionRequest> kafkaTemplate) {
        this.kafkaTemplate = kafkaTemplate;
    }


    public void sendMessage(TransactionRequest message) {
        kafkaTemplate.send(TOPIC, message);
        System.out.println("Message sent to Kafka: " + message);
    }
}
