package com.example.transaction_intelligence_platform.services;

import java.time.Duration;
import java.util.List;

import org.slf4j.Logger;
import org.slf4j.LoggerFactory;
import org.springframework.beans.factory.annotation.Autowired;
import org.springframework.beans.factory.annotation.Value;
import org.springframework.data.redis.core.RedisOperations;
import org.springframework.data.redis.core.SessionCallback;
import org.springframework.data.redis.core.StringRedisTemplate;
import org.springframework.http.HttpEntity;
import org.springframework.http.HttpHeaders;
import org.springframework.http.MediaType;
import org.springframework.kafka.annotation.KafkaListener;
import org.springframework.stereotype.Service;
import org.springframework.web.client.RestTemplate;

import com.example.transaction_intelligence_platform.dto.FraudResponseDTO;
import com.example.transaction_intelligence_platform.dto.MLRequestDTO;
import com.example.transaction_intelligence_platform.dto.MLResponseDTO;
import com.example.transaction_intelligence_platform.dto.TransactionEvent;
import com.example.transaction_intelligence_platform.dto.TransactionRequest;

import jakarta.annotation.PostConstruct;

@Service
public class FraudService {

    @Autowired
    private RestTemplate restTemplate;

    private static final Logger log =
        LoggerFactory.getLogger(FraudService.class);

    @Autowired
    private StringRedisTemplate redisTemplate;


    @Value("${ml.url}")
    private String mlUrl;

    @PostConstruct
    public void init() {
        System.out.println("FraudService initialized!");
    }


    // ===================== Kafka Consumer service =====================
    @KafkaListener(topics = "txn-topic", groupId = "fraud-group", containerFactory = "kafkaListenerContainerFactory")
    public void consume(TransactionRequest message) throws Exception {
        System.out.println("FraudService received: " + message);
    }

    // ML Processing function call by controller, return data to frontend app.js
    public FraudResponseDTO processTransaction(TransactionRequest message) {

        TransactionEvent event = toEvent(message);

        MLRequestDTO features = buildFeatures(event);
        log.info("Generated Features: {}", features);

        MLResponseDTO mlResp = callML(features);

        log.info(
            "RISK={} DECISION={} SOURCE={}",
            mlResp.getRisk_score(),
            mlResp.getDecision(),
            mlResp.getSource()
        );

        if ("BLOCK".equals(mlResp.getDecision())) {
            redisTemplate.opsForValue()
                    .set("blocked_device:" + event.getDeviceId(), "1");
        }

        return new FraudResponseDTO(
                "Transaction processed",
                features,
                mlResp.getRisk_score(),
                mlResp.getDecision(),
                mlResp.getSource()
        );
    }


    // ===================== pushing data to redis for finding cumalative features daat from transaction input====================
    private MLRequestDTO buildFeatures(TransactionEvent row) {

        MLRequestDTO f = new MLRequestDTO();

        String acct   = row.getAccountId();
        String device = row.getDeviceId();
        String user   = row.getUserId();
        double amount = row.getAmount();
        boolean isFailed = Boolean.TRUE.equals(row.isFailed());

        // -------- Redis Keys definition
        String kD  = "a:" + acct + ":d";   // Account devices
        String kS  = "a:" + acct + ":s30";  // transaction sum in 30 days
        String kC  = "a:" + acct + ":c30";  // count of transactions
        String k1  = "a:" + acct + ":1m";   // transactions in 1 min
        String k5  = "a:" + acct + ":5m";   // transactions in 5 min
        String kF  = "a:" + acct + ":f10";  // transactions failed in 10 min
        String kDA = "d:" + device + ":a";  // no of accounts in device
        String kDT = "d:" + device + ":t";  // no of transaction done through device
        String kUD = "u:" + user + ":d";    // user transaction count daily

        // -------- REDIS PIPELINE CREATION--------
        List<Object> res = redisTemplate.executePipelined(
            new SessionCallback<Void>() {
                @Override
                public <K, V> Void execute(RedisOperations<K, V> operations) {

                    StringRedisTemplate ops = (StringRedisTemplate) operations;

                    ops.opsForSet().isMember(kD, device);
                    ops.opsForSet().add(kD, device);

                    ops.opsForValue().get(kS);
                    ops.opsForValue().get(kC);
                    ops.opsForValue().increment(kS, amount);
                    ops.opsForValue().increment(kC);
                    ops.expire(kS, Duration.ofDays(30));
                    ops.expire(kC, Duration.ofDays(30));

                    ops.opsForValue().increment(k1);
                    ops.getExpire(k1);

                    ops.opsForValue().increment(k5);
                    ops.getExpire(k5);

                    if (isFailed) {
                        ops.opsForValue().increment(kF);
                        ops.getExpire(kF);
                    } else {
                        ops.opsForValue().get(kF);
                    }

                    ops.opsForSet().add(kDA, acct);
                    ops.opsForSet().size(kDA);

                    ops.opsForValue().increment(kDT);
                    ops.getExpire(kDT);

                    ops.opsForValue().increment(kUD);
                    ops.getExpire(kUD);
                    ops.opsForValue().get(kUD);

                    return null;
                }
            }
        );

        // --------OUTPUT of REDIS--------
        int i = 0;

        boolean deviceSeen = Boolean.TRUE.equals(res.get(i++));
        i++; // sadd

        double sum30 = toDouble(res.get(i++));
        double cnt30 = toDouble(res.get(i++));
        i += 4; // incr/incr/expire/expire

        long tx1  = toLong(res.get(i));
        long ttl1 = toLong(res.get(i + 1));
        i += 2;

        long tx5  = toLong(res.get(i));
        long ttl5 = toLong(res.get(i + 1));
        i += 2;

        long fail10;
        Long ttlF = null;

        if (isFailed) {
            fail10 = toLong(res.get(i));
            ttlF   = toLong(res.get(i + 1));
            i += 2;
        } else {
            fail10 = toLong(res.get(i));
            i += 1;
        }

        long devAccts = toLong(res.get(i));
        i += 2;

        long devTxns = toLong(res.get(i));
        long ttlDT   = toLong(res.get(i + 1));
        i += 2;

        long daily = toLong(res.get(i));
        long ttlUD = toLong(res.get(i + 1));

        // -------- TTL SETTING--------
        if (ttl1 == -1) redisTemplate.expire(k1, Duration.ofSeconds(60));
        if (ttl5 == -1) redisTemplate.expire(k5, Duration.ofSeconds(300));
        if (isFailed && ttlF != null && ttlF.longValue() == -1)
            redisTemplate.expire(kF, Duration.ofSeconds(600));
        if (ttlDT == -1) redisTemplate.expire(kDT, Duration.ofSeconds(600));
        if (ttlUD == -1) redisTemplate.expire(kUD, Duration.ofDays(1));

        // -------- FEATURES --------
        double amountRatio =
                cnt30 < 3 ? 1.0 : Math.min(amount / (sum30 / cnt30), 20.0);

        // Setting input data for Machine Learning

        f.setDevice_new(deviceSeen ? 0 : 1);
        f.setAmount_ratio_30d(round(amountRatio, 2));
        f.setTxns_1min(tx1);
        f.setTxns_5min(tx5);
        f.setFailed_txns_10min((int) fail10);
        f.setDevice_accounts_score(devAccts);
        f.setDevice_txns_score(devTxns);
        f.setAccount_age_days(fetchAccountAge(acct));
        f.setUser_daily_txn_count((int) daily);

        return f;
    }

    // ===================== ML Analysis =====================
private MLResponseDTO callML(MLRequestDTO dto) {

    HttpHeaders headers = new HttpHeaders();
    headers.setContentType(MediaType.APPLICATION_JSON);

    HttpEntity<MLRequestDTO> entity =
            new HttpEntity<>(dto, headers);

    return restTemplate.postForObject(
            mlUrl,
            entity,
            MLResponseDTO.class
    );
}

    // calling functions 
    private TransactionEvent toEvent(TransactionRequest r) {
        TransactionEvent e = new TransactionEvent();
        e.setAccountId(r.getAccountId());
        e.setDeviceId(r.getDeviceId());
        e.setUserId(r.getUserId());
        e.setAmount(r.getAmount());
        e.setFailed(r.getIsFailed());
        return e;
    }

    private long toLong(Object o) {
        return o == null ? 0L : Long.parseLong(o.toString());
    }

    private double toDouble(Object o) {
        return o == null ? 0.0 : Double.parseDouble(o.toString());
    }

    private double round(double v, int p) {
        double m = Math.pow(10, p);
        return Math.round(v * m) / m;
    }

    private int fetchAccountAge(String acct) {
        return 30;
    }
}
