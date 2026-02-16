package com.example.transaction_intelligence_platform.model;

import jakarta.persistence.*;
import lombok.*;
import java.time.LocalDateTime;
import org.hibernate.annotations.CreationTimestamp;

@Entity
@Table(name="transactions")
@Getter @Setter @Builder
@NoArgsConstructor @AllArgsConstructor
public class transactions {

    @Id
    @Column(name="txn_no")
    private String txnNo;

    private Long userId;
    private String acctNumber;
    private Double amount;
    private String currency;
    private String merchant;
    private String merchantCategory;
    private String paymentMethod;
    private String location;
    private Boolean verifiedFlg;
    private String ipAddress;
    private String deviceId;

    @CreationTimestamp
    private LocalDateTime createdAt;
}

