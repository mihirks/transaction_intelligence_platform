package com.example.transaction_intelligence_platform.model;

import jakarta.persistence.*;
import lombok.*;
import java.time.LocalDateTime;
import org.hibernate.annotations.CreationTimestamp;

@Entity
@Table(name="risk_scores")
@Getter @Setter @Builder
@NoArgsConstructor @AllArgsConstructor
public class riskScore {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long riskId;

    private Long userId;
    private String txnId;

    private Double velocityScore;
    private Double deviceRiskScore;
    private Double behaviourRiskScore;

    private String modelVersion;

    @CreationTimestamp
    private LocalDateTime createdAt;
}

