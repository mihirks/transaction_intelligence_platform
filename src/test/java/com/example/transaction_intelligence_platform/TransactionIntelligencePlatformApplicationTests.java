package com.example.transaction_intelligence_platform;

import org.junit.jupiter.api.Test;
import org.springframework.boot.test.context.SpringBootTest;
//import org.springframework.boot.test.mock.mockito.MockBean;

import com.example.transaction_intelligence_platform.kafka.KafkaProducer;
import org.springframework.test.context.bean.override.mockito.MockitoBean;

//import org.springframework.boot.test.mock.mockito.MockBean;

@SpringBootTest
class TransactionIntelligencePlatformApplicationTests {

    @MockitoBean
    private KafkaProducer kafkaProducer;

    @Test
    void contextLoads() {
        // This verifies that the Spring context starts successfully with KafkaProducer mocked
    }
}
