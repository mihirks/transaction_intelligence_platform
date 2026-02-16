package com.example.transaction_intelligence_platform.dto;


import lombok.Data;

@Data
public class MLResponseDTO {
    private String decision;
    private double risk_score;
    private String source;
}