package com.example.transaction_intelligence_platform.controller;

import java.time.LocalDateTime;
import org.springframework.http.ResponseEntity;
import org.springframework.web.bind.annotation.PostMapping;
import org.springframework.web.bind.annotation.RequestBody;
import org.springframework.web.bind.annotation.RequestMapping;
import org.springframework.web.bind.annotation.RestController;
import com.example.transaction_intelligence_platform.dto.FraudResponseDTO;
import com.example.transaction_intelligence_platform.dto.TransactionRequest;
import com.example.transaction_intelligence_platform.kafka.KafkaProducer;
import com.example.transaction_intelligence_platform.services.FraudService;

import lombok.RequiredArgsConstructor;

@RestController
@RequestMapping("/api/txn")
@RequiredArgsConstructor
public class FraudController {

    private final KafkaProducer producerService;
    private final FraudService fraudService;

    @PostMapping
    public ResponseEntity<FraudResponseDTO> submitTxn(@ RequestBody TransactionRequest req) throws Exception {

        req.setTimestamp(LocalDateTime.now().toString());
        req.setIsFailed(false);
        req.setLabel(0);

        // this is producer ,sending data to consumer
        producerService.sendMessage(req);

        // Analysis of transaction through ML FraudService 
        FraudResponseDTO response = fraudService.processTransaction(req);
        
        // Output to React Frontend
        return ResponseEntity.ok(response);
    }
}
