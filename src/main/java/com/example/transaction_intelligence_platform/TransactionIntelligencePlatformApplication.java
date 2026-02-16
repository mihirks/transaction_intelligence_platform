package com.example.transaction_intelligence_platform;

import org.springframework.boot.SpringApplication;
import org.springframework.boot.autoconfigure.SpringBootApplication;
import org.springframework.kafka.annotation.EnableKafka;

@EnableKafka
@SpringBootApplication
public class TransactionIntelligencePlatformApplication {

    public static void main(String[] args) {
        SpringApplication.run(TransactionIntelligencePlatformApplication.class, args);
    }

}
