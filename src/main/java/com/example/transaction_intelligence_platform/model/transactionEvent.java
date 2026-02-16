package com.example.transaction_intelligence_platform.model;

import lombok.Getter;
import lombok.Setter;
import lombok.NoArgsConstructor;
import lombok.AllArgsConstructor;

@Getter
@Setter
@NoArgsConstructor
@AllArgsConstructor

public class transactionEvent {
    private Long userId;
    private String accountNumber;
    private Double amount;
    private String merchant;
    private String currency;
    private String location;
}
