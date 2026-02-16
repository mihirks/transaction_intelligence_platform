package com.example.transaction_intelligence_platform.model;
import jakarta.persistence.*;
import lombok.*;
import java.time.LocalDateTime;

import org.hibernate.annotations.UpdateTimestamp;


@Entity
@Table(name="fraud_user_profile")
@Getter @Setter @Builder
@NoArgsConstructor @AllArgsConstructor
public class fraudUserProfile {

    @Id
    private Long userId;

    private String riskBand;
    private String lastDevice;
    private LocalDateTime lastTxnTime;

    private Integer txns1min;
    private Integer txns10min;
    private Integer txns1hr;

    private Integer uniqueMerchant1min;
    private Integer uniqueMerchant5min;

    @UpdateTimestamp
    private LocalDateTime updatedAt;
}

