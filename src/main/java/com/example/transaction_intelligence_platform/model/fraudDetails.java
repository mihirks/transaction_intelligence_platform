package com.example.transaction_intelligence_platform.model;
import jakarta.persistence.*;
import lombok.*;
import java.time.LocalDateTime;
import org.hibernate.annotations.CreationTimestamp;

@Entity
@Table(name="fraud_details")
@Getter @Setter @Builder
@NoArgsConstructor @AllArgsConstructor
public class fraudDetails {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long fraudId;

    private Long userId;

    private Double amount1min;
    private Double amount5min;
    private Double amount10min;
    private Integer failedTxns;
    private Integer deviceSwitch;

    @CreationTimestamp
    private LocalDateTime createdAt;
}

