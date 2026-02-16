package com.example.transaction_intelligence_platform.dto;

import lombok.Data;

@Data
public class TransactionEvent {

    private String timestamp;
    private String accountId;
    private String userId;
    private String deviceId;
    private double amount;
    private boolean isFailed;
    private int label;
}
