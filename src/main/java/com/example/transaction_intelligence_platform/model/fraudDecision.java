package com.example.transaction_intelligence_platform.model;

import jakarta.persistence.*;
import lombok.*;
import java.time.LocalDateTime;
import org.hibernate.annotations.CreationTimestamp;

@Entity
@Table(name="fraud_decisions")
@Getter @Setter @Builder
@NoArgsConstructor @AllArgsConstructor
public class fraudDecision {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long decisionId;

    private Long userId;
    private Long riskId;
    private String txnId;

    private Double fraudScore;
    private String decision;       // APPROVE, BLOCK, REVIEW
    private String ruleTriggered;

    @CreationTimestamp
    private LocalDateTime createdAt;
}
