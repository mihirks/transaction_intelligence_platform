package com.example.transaction_intelligence_platform.dto;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@NoArgsConstructor
@AllArgsConstructor
public class TransactionRequest {

    private String timestamp;
    private String accountId;
    private String userId;
    private String deviceId;
    private double amount;
    private Boolean isFailed;
    private int label;
}