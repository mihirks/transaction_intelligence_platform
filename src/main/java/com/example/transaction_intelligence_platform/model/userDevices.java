package com.example.transaction_intelligence_platform.model;

import jakarta.persistence.*;
import lombok.*;
import java.time.LocalDateTime;
import org.hibernate.annotations.CreationTimestamp;

@Entity
@Table(name="user_devices")
@Getter @Setter @Builder
@NoArgsConstructor @AllArgsConstructor
public class userDevices {

    @Id
    @GeneratedValue(strategy = GenerationType.IDENTITY)
    private Long id;

    private Long userId;
    private String deviceId;
    private String ip;
    private Boolean trustedFlg;

    @CreationTimestamp
    private LocalDateTime firstUsed;

    private LocalDateTime lastUsed;
}

