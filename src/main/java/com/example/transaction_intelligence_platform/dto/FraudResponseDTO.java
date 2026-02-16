package com.example.transaction_intelligence_platform.dto;

import lombok.AllArgsConstructor;
import lombok.Data;
import lombok.NoArgsConstructor;

@Data
@AllArgsConstructor
@NoArgsConstructor
public class FraudResponseDTO {

    private String message;
    private MLRequestDTO generatedFeatures;
    private double risk;
    private String decision;
    private String source;
}
