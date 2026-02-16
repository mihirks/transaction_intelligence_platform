package com.example.transaction_intelligence_platform.model;
import jakarta.persistence.*;
import lombok.*;
import java.time.LocalDateTime;
import org.hibernate.annotations.CreationTimestamp;
@Entity
@Table(name="accounts")
@Getter @Setter @Builder
@NoArgsConstructor @AllArgsConstructor
public class accounts {

    @Id
    @Column(name="acct_number")
    private String acctNumber;

    private Long userId;
    private String kycStatus;
    private Double balance;
    private Double lockAmount;
    private Boolean tranLock;
    private String currency;
    private Boolean closureFlg;
    private String status;

    @CreationTimestamp
    private LocalDateTime openedAt;
}

