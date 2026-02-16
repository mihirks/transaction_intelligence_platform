package com.example.transaction_intelligence_platform.dto;

import lombok.Data;

@Data
public class MLRequestDTO {

    private int device_new;
    private double amount_ratio_30d;
    private long txns_1min;
    private long txns_5min;
    private int failed_txns_10min;
    private double device_accounts_score;
    private double device_txns_score;
    private int account_age_days;
    private int user_daily_txn_count;
}
