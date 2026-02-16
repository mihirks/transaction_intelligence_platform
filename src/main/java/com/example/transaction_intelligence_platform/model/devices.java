package com.example.transaction_intelligence_platform.model;

import jakarta.persistence.*;
import lombok.*;
import java.time.LocalDateTime;
import org.hibernate.annotations.CreationTimestamp;

@Entity
@Table(name="devices")
@Getter @Setter @Builder
@NoArgsConstructor @AllArgsConstructor
public class devices {

    @Id
    private String deviceId;

    private String deviceType;
    private String os;
    private String browser;
    private Boolean blacklistFlg;
    private String riskLevel;

    @CreationTimestamp
    private LocalDateTime firstSeen;

    private LocalDateTime lastSeen;
}

