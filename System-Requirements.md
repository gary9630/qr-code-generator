# QR Code Generator

## System Requirements

Build a dynamic QR code system where:
- Users submit a long URL and get back a short URL token + QR code image
- The QR code encodes a short URL that redirects (302) to the original URL via your server
- Users can modify the target URL after QR code creation
- Users can delete a QR code (soft delete)
- Users can optionally set an expiration timestamp on create or update
- Deleted or expired links return appropriate HTTP status codes
- URL validation: format check, normalization, malicious URL blocking

## Design Questions

Answer these before you start coding:

1. **Static vs Dynamic QR Code:** Why does this system use dynamic QR codes (encode short URL) instead of static (encode original URL directly)? When would you choose static instead?

2. **Token Generation:** How will you generate short URL tokens? What happens when two different URLs produce the same token? How does collision probability change as the number of tokens grows?

3. **Redirect Strategy:** Why 302 (temporary) instead of 301 (permanent)? What are the trade-offs for analytics, URL modification, and latency?

4. **URL Normalization:** What normalization rules do you need? Why is `http://Example.com/` and `https://example.com` potentially the same URL?

5. **Error Semantics:** What should happen when someone scans a deleted link vs a non-existent link? Should the HTTP status codes be different?

## Verification

Your prototype should pass all of these:

```bash
# Create a QR code
curl -X POST http://localhost:8000/api/qr/create \
  -H "Content-Type: application/json" \
  -d '{"url": "https://example.com"}'
# → 200, returns {"token": "...", "short_url": "...", "qr_code_url": "...", "original_url": "..."}

# Redirect
curl -o /dev/null -w "%{http_code}" http://localhost:8000/r/{token}
# → 302

# Get info
curl http://localhost:8000/api/qr/{token}
# → 200, returns token metadata

# Update target URL
curl -X PATCH http://localhost:8000/api/qr/{token} \
  -H "Content-Type: application/json" \
  -d '{"url": "https://new-url.com"}'
# → 200

# Redirect now goes to new URL
curl -o /dev/null -w "%{redirect_url}" http://localhost:8000/r/{token}
# → https://new-url.com

# Delete
curl -X DELETE http://localhost:8000/api/qr/{token}
# → 200

# Redirect after delete
curl -o /dev/null -w "%{http_code}" http://localhost:8000/r/{token}
# → 410

# Non-existent token
curl -o /dev/null -w "%{http_code}" http://localhost:8000/r/INVALID
# → 404

# QR code image
# (create a new one first, then)
curl -o /dev/null -w "%{http_code} %{content_type}" http://localhost:8000/api/qr/{token}/image
# → 200 image/png

# Analytics
curl http://localhost:8000/api/qr/{token}/analytics
# → 200, returns {"token": "...", "total_scans": N, "scans_by_day": [...]}
```

## Suggested Tech Stack

Python + FastAPI recommended, but you may use any language/framework.

---

下面我會把這個 prototype 當成「**Dynamic QR Code + URL Shortener + Redirect Service + Analytics**」來設計。核心判斷是：**QR code 本身只放短網址 `/r/{token}`，真正的長網址、刪除狀態、過期時間、惡意 URL 判定、掃描統計都由後端控制**。這和典型 URL shortener 的設計非常接近：建立短網址、用短網址 redirect 到原始 URL、並考慮高可用與擴展性；Alex Xu 的 URL shortener 章節也把這三件事列為基本 use cases。

---

## 建議的整體設計

```text
User / Admin
   |
   | POST /api/qr/create
   v
FastAPI API Server
   |-- URL validation / normalization / malicious URL check
   |-- Token generator
   |-- QR image generator
   |
   v
Database
   |-- qr_links
   |-- qr_scan_events
   |
Scanner / Browser
   |
   | GET /r/{token}
   v
Redirect Handler
   |-- token exists?
   |-- deleted?
   |-- expired?
   |-- target still allowed?
   |-- record analytics
   |
   v
302 Location: target_url
```

對 prototype 來說，FastAPI + SQLite/PostgreSQL 就夠。若之後變成 production，可以加 Redis 快取 `token -> target_url/status/expires_at`，但 redirect response 本身不要被長期快取，否則會破壞「可修改 URL、可刪除、可過期」的需求。

建議資料表：

```sql
qr_links (
  id BIGSERIAL PRIMARY KEY,
  token VARCHAR(32) UNIQUE NOT NULL,
  original_url TEXT NOT NULL,
  normalized_url TEXT NOT NULL,
  status VARCHAR(20) NOT NULL DEFAULT 'active', -- active, deleted, blocked
  expires_at TIMESTAMPTZ NULL,
  created_at TIMESTAMPTZ NOT NULL,
  updated_at TIMESTAMPTZ NOT NULL,
  deleted_at TIMESTAMPTZ NULL
);

qr_scan_events (
  id BIGSERIAL PRIMARY KEY,
  qr_link_id BIGINT NOT NULL REFERENCES qr_links(id),
  scanned_at TIMESTAMPTZ NOT NULL,
  ip_hash TEXT NULL,
  user_agent TEXT NULL,
  referer TEXT NULL
);
```

---

# 1. Static vs Dynamic QR Code

這個系統應該使用 **dynamic QR code**，也就是 QR code 編碼的是：

```text
https://your-domain.com/r/{token}
```

而不是直接編碼：

```text
https://very-long-original-url.com/path?... 
```

原因有幾個。

第一，**target URL 可以修改**。QR code 一旦印出來或被分享出去，內容就無法改。如果 QR code 直接放原始 URL，後續想把 `https://old-url.com` 改成 `https://new-url.com` 是做不到的。Dynamic QR 的 QR 圖片不變，變的是資料庫裡 `token -> normalized_url` 的 mapping。

第二，**可以支援刪除與過期**。如果 QR code 直接指向原始 URL，你無法從中間攔截請求，也就無法讓 deleted link 回傳 410、expired link 回傳 410。Dynamic QR 因為每次都先打到 `/r/{token}`，所以可以在 redirect 前檢查狀態。

第三，**可以做 analytics**。每次 scan 都會經過你的 redirect server，因此可以記錄 `scanned_at`、user agent、IP hash、referer、地區、裝置類型等。如果用 static QR code 直接導到原始網站，你的系統完全看不到掃描事件。URL shortener 的設計裡也通常會把 redirect mapping 放在 cache/DB 中，因為讀取量通常高於寫入量；加入 analytics 也是 URL shortener 的常見延伸。

第四，**QR code 更小、更容易掃描**。長 URL 越長，QR code 越密，越不容易被手機快速掃到。短網址通常只有幾十個字元，QR code 會更簡單。

代價是：dynamic QR 需要你的 server 長期可用。server 掛掉、domain 過期、TLS 憑證失效，都會讓所有 QR code 失效；而且每次 scan 多了一次 server hop，latency 會比 static QR 稍高。

我會在這些情境選 static QR code：target 永遠不會變、不需要 analytics、不需要刪除或過期、不想依賴後端服務，例如 Wi-Fi 設定、名片固定網址、產品包裝上的永久說明頁、或離線場景。Static QR 最大優點是簡單、便宜、沒有 redirect server 的可用性風險。

---

# 2. Token Generation

我會把 token 當成一個 **不可猜、短、URL-safe、唯一** 的識別碼。

對 prototype，推薦：

```text
base62 random token, length = 8 ~ 10
alphabet = 0-9, a-z, A-Z
```

例如：

```text
aZ91kLm8
```

產生流程：

```text
1. 使用 cryptographically secure random generator 產生 token
2. INSERT INTO qr_links(token, normalized_url, ...)
3. token 欄位有 UNIQUE constraint
4. 如果 INSERT 發生 unique violation，重新產生 token 再 retry
```

資料庫的 unique constraint 是最後防線。不能只靠程式記憶體判斷「應該不會撞」，因為 production 會有多個 API server 並行建立 QR code。

---

## 兩種常見 token 策略

### 策略 A：Random Base62 Token

優點是不可預測，比較不容易被人枚舉掃描：

```text
/r/aZ91kLm8
/r/7xQaP10z
```

缺點是理論上會 collision，所以必須靠 DB unique constraint + retry。

### 策略 B：Unique ID + Base62

例如先產生自增 ID 或 Snowflake ID：

```text
id = 2009215674938
base62(id) = zn9edcu
```

這種方式只要 ID generator 正確，就不會 collision。Alex Xu 的 URL shortener 章節也比較了「hash + collision resolution」與「base62 conversion」兩種方式；base62 conversion 的優點是 collision 幾乎可以由 unique ID 保證避免，但缺點是 token 會隨 ID 增加而可預測。

對這個 QR generator，我會偏向 **random token**，因為 QR code 可能公開印在海報、包裝、傳單上，不希望使用者很容易猜到別人的 token。

---

## 如果兩個不同 URL 產生同一個 token 怎麼辦？

不可以覆蓋原本資料。正確處理是：

```text
if token not exists:
    create
else if token exists and belongs to same QR object:
    return existing
else:
    generate another token and retry
```

如果你採用「hash(original_url) 前 7 碼」這類 deterministic hash，collision 時要 append salt 或 nonce 再 hash 一次，直到 token 不存在。Alex Xu 書中也提到，截斷 hash 會造成 collision，需要額外 collision resolution；但每次查 DB 確認短網址是否存在會有成本，可以用 Bloom filter 改善。

對 QR 系統來說，我不建議預設「同一個 normalized URL 回傳同一個 token」，因為不同 QR code 可能代表不同 campaign、不同海報、不同客戶，即使 target URL 相同，也應該各自有獨立 analytics。

---

## Collision probability 會怎麼成長？

假設 token space 大小是：

```text
M = 62^L
```

其中 `L` 是 token 長度。當已經產生 `n` 個 token 時，至少發生一次 collision 的近似機率是生日悖論：

```text
P(collision) ≈ 1 - exp(-n(n - 1) / (2M))
```

重點是：**collision probability 不是線性成長，而是大約跟 `n²` 成長**。token 數量越接近 `sqrt(M)`，collision 就越明顯。

幾個直覺數字：

| Token 長度 | Token space | 1M tokens collision 風險 | 10M tokens collision 風險 | 100M tokens collision 風險 |
| -------: | ----------: | ---------------------: | ----------------------: | -----------------------: |
|        7 |       3.52T |                  約 13% |                    幾乎必撞 |                     幾乎必撞 |
|        8 |        218T |                約 0.23% |                   約 20% |                     幾乎必撞 |
|       10 |        839P |                   幾乎 0 |                約 0.006% |                   約 0.6% |
|       12 |     3.22e21 |                   幾乎 0 |                    幾乎 0 |                     幾乎 0 |

Prototype 用 8 位可以，但如果你想做真正服務，建議從 **10 或 12 位 base62 random token** 開始。QR code 不會因為 10 位 token 多幾個字元就明顯變難掃，但 collision 風險會下降很多。

---

# 3. Redirect Strategy：為什麼用 302 而不是 301？

這個系統應該用 **302 temporary redirect**，不是 301 permanent redirect。

原因是你的需求明確包含：

```text
Users can modify the target URL after QR code creation
Users can delete a QR code
Users can set expiration timestamp
Analytics
```

301 的意思是「永久搬移」。瀏覽器、代理、CDN 可能會快取 301 結果。快取之後，使用者再次打開同一個短網址時，可能不會再回到你的 redirect server，而是直接前往舊的 long URL。這會造成三個問題：

第一，**URL 修改可能不生效**。你把 target 從 `old-url.com` 改成 `new-url.com`，但使用者瀏覽器已經記住 301，仍然直接去 old URL。

第二，**analytics 會失真**。如果後續掃描不再經過你的 server，你就無法記錄 scan event。Alex Xu 的 URL shortener 設計裡也特別提到，301 可以減少 server load，因為後續請求可能不再進 URL shortening server；但如果 analytics 很重要，302 較適合，因為每次都會先打到 shortening service。

第三，**刪除與過期可能失效**。如果使用者曾經拿到 301 cache，即使你後來 soft delete 或設定過期，他可能仍被瀏覽器直接導到原始 URL，繞過你的 410 檢查。

所以 active redirect 應該：

```http
HTTP/1.1 302 Found
Location: https://new-url.com
Cache-Control: no-store, max-age=0
```

也可以用 307 Temporary Redirect，但 302 對一般瀏覽器與 QR scan 場景最常見、相容性最高。307 會更嚴格保留 HTTP method，但 QR scan 幾乎都是 GET，所以 302 足夠。

302 的代價是每次掃描都要打到你的 server，latency 與 server load 會較高。這可以用 Redis cache、讀寫分離、stateless API server、水平擴展改善。Alex Xu 的 URL redirect deep dive 也提到，因為 read 多於 write，可以把 `<shortURL, longURL>` mapping 放到 cache 來提升 redirect 效能。

---

# 4. URL Normalization

URL normalization 的目標不是「把所有看起來像的 URL 都硬合併」，而是：

```text
1. 避免重複資料
2. 避免安全問題
3. 讓 redirect target 格式穩定
4. 不要改壞原始 URL 的語意
```

我會分成兩個欄位：

```text
original_url: 使用者輸入的 URL，用於顯示與 audit
normalized_url: 實際 redirect 使用的 URL
```

另外可選：

```text
canonical_key: 用於 dedup 的標準化 key
```

---

## 基本 normalization rules

建議規則如下：

| 類型               | 規則                                                    | 原因                                 |
| ---------------- | ----------------------------------------------------- | ---------------------------------- |
| Whitespace       | trim 前後空白，拒絕 CR/LF                                    | 避免 header injection                |
| Scheme           | 只允許 `http` / `https`，最好 production 只允許 `https`        | 阻擋 `javascript:`, `data:`, `file:` |
| Host             | host lowercase                                        | domain name 大小寫不敏感                 |
| IDN              | Unicode domain 轉 punycode                             | 避免不同表示法造成混淆                        |
| Port             | 移除 default port：`:80` for http、`:443` for https       | 避免重複                               |
| Path             | 空 path 視為 `/`；處理 `.`、`..` segment                     | 避免等價 path 重複                       |
| Percent encoding | 對 percent-encoding 做一致化，但不要亂 decode reserved chars    | 避免改變語意                             |
| Query            | 預設保留原順序，不任意排序                                         | 有些後端 query order 可能有語意             |
| Fragment         | 若使用者輸入 `#section`，redirect URL 可保留；但安全檢查通常忽略 fragment | fragment 不會送到 server，但會影響瀏覽器定位     |
| Tracking params  | 不預設移除 `utm_*`                                         | 移除可能破壞行銷追蹤目的                       |

---

## `http://Example.com/` 和 `https://example.com` 為什麼「可能」是同一 URL？

它們有幾個部分可以被視為等價：

```text
Example.com == example.com
https://example.com == https://example.com/
```

domain name 大小寫不敏感，而空 path 在很多情況下等同 `/`。

但是：

```text
http://example.com/
https://example.com/
```

嚴格來說不是同一個 URL，因為 scheme 不同，origin 也不同。HTTP 和 HTTPS 可能指向不同服務、不同內容、不同安全語意。只是現代網站常常會把 HTTP redirect 到 HTTPS，所以「在很多實務網站上」它們最後看到的內容可能相同。

因此我會採取保守策略：

```text
- 不自動把 http 合併成 https
- 但 production 可以選擇直接拒絕 http，要求 https
- 或使用者輸入 example.com 時，UX 上補成 https://example.com
```

不要為了 dedup 過度 canonicalize，否則可能把兩個語意不同的 URL 合併成同一個 QR code。

---

## Malicious URL blocking

你的系統本質上是一個 open redirect service，因此很容易被拿來做 phishing。至少要做：

```text
1. Reject non-http(s) scheme:
   javascript:, data:, file:, ftp:, chrome:, intent:

2. Reject invalid host:
   empty host, malformed domain, newline injection

3. Optionally reject credentials in URL:
   https://user:pass@example.com
   這種 URL 很容易拿來混淆使用者

4. Block localhost / private IP / link-local:
   127.0.0.1, localhost, 10.0.0.0/8, 192.168.0.0/16, 169.254.0.0/16
   尤其是你未來若會 server-side fetch metadata 或 preview image，這會變成 SSRF 風險

5. Integrate malicious URL intelligence:
   Safe Browsing、內部 blocklist、abuse report list

6. Rate limit create/update API:
   避免被大量建立釣魚短網址
```

Create/update 時如果 URL 格式錯誤，可以回：

```http
400 Bad Request
```

或 FastAPI 常見的：

```http
422 Unprocessable Entity
```

如果格式正確但被判定為惡意 URL，建議回：

```http
403 Forbidden
```

或：

```http
422 Unprocessable Entity
```

Prototype 可以簡化成 400/422，但 production 建議區分「格式錯誤」和「安全政策阻擋」。

---

# 5. Error Semantics：Deleted vs Non-existent 要不要不同？

我會讓它們不同：

```text
Non-existent token -> 404 Not Found
Deleted token      -> 410 Gone
Expired token      -> 410 Gone
```

原因是語意不同。

`404 Not Found` 表示這個 token 從來不存在，或至少 public endpoint 不承認它存在。

`410 Gone` 表示這個 token 曾經存在，但現在不可用。這正好符合 soft delete，也符合 expiration。你的 verification 也明確要求：

```bash
/r/{deleted_token} -> 410
/r/INVALID         -> 404
```

這是合理設計。

---

## 建議 status code matrix

| 情境                  | `/r/{token}` status | 原因                                |
| ------------------- | ------------------: | --------------------------------- |
| token 存在、active、未過期 |                 302 | 導向目前 target URL                   |
| token 不存在           |                 404 | 沒有這個資源                            |
| token 格式非法          |           404 或 400 | public redirect 建議 404；API 可用 400 |
| token 已 soft delete |                 410 | 曾經存在，但已移除                         |
| token 已 expired     |                 410 | 曾經存在，但已過期                         |
| target URL 後來被判定惡意  |          403 或安全警告頁 | 不應繼續 redirect                     |
| create URL 格式錯誤     |           400 / 422 | client input 不合法                  |
| create URL 被安全政策阻擋  |           403 / 422 | URL 合法但不允許                        |

對 public redirect endpoint，我會避免洩漏太多細節。雖然 410 可以告訴外界「這個 token 曾經存在」，但這正是 QR 掃描者需要知道的狀態。如果你的產品是高隱私場景，可以把 deleted 也回 404，避免 token enumeration，但這會和目前 verification 不一致。

---

# Prototype 應符合的具體行為

## Create

```http
POST /api/qr/create
```

Input:

```json
{
  "url": "https://example.com",
  "expires_at": "2026-12-31T23:59:59Z"
}
```

Output:

```json
{
  "token": "aZ91kLm8",
  "short_url": "http://localhost:8000/r/aZ91kLm8",
  "qr_code_url": "http://localhost:8000/api/qr/aZ91kLm8/image",
  "original_url": "https://example.com",
  "normalized_url": "https://example.com/"
}
```

HTTP purist 會用 `201 Created`，但你的 verification 要 200，所以 prototype 回 200 沒問題。

---

## Redirect

```http
GET /r/{token}
```

Active:

```http
302 Found
Location: https://new-url.com
Cache-Control: no-store, max-age=0
```

Redirect 前做：

```text
1. 查 token
2. token 不存在 -> 404
3. deleted_at != null or status = deleted -> 410
4. expires_at != null and now >= expires_at -> 410
5. target blocked -> 403
6. 寫入 scan event
7. 回 302
```

Analytics 寫入在 prototype 可以同步做；production 建議丟 message queue 或 background task，避免 redirect latency 被 analytics DB insert 拖慢。大系統裡 message queue 常用來解耦元件，使 producer/consumer 可以獨立擴展，這也是典型 scalable system 的做法。

---

## Update

```http
PATCH /api/qr/{token}
```

允許更新：

```json
{
  "url": "https://new-url.com",
  "expires_at": "2027-01-01T00:00:00Z"
}
```

行為：

```text
- token 不存在 -> 404
- token deleted -> 410 或 409
- URL invalid -> 400/422
- URL malicious -> 403/422
- 更新 normalized_url、expires_at、updated_at
- 清掉 Redis cache 裡的 token mapping
- 回 200
```

---

## Delete

```http
DELETE /api/qr/{token}
```

建議 soft delete：

```sql
UPDATE qr_links
SET status = 'deleted',
    deleted_at = now(),
    updated_at = now()
WHERE token = :token;
```

回應：

```json
{
  "token": "aZ91kLm8",
  "status": "deleted"
}
```

DELETE 可以設計成 idempotent：已經 deleted 再 delete 一次仍回 200，這會讓 client retry 更安全。

---

## QR image

```http
GET /api/qr/{token}/image
```

回：

```http
200 OK
Content-Type: image/png
```

QR image 裡面應該只放：

```text
http://localhost:8000/r/{token}
```

不是原始 URL。

QR image 本身可以長期 cache，因為 token 不變；即使 target URL 修改，QR image 也不需要變。但 `/r/{token}` redirect response 不要長期 cache。

---

## Analytics

```http
GET /api/qr/{token}/analytics
```

Output:

```json
{
  "token": "aZ91kLm8",
  "total_scans": 42,
  "scans_by_day": [
    {"date": "2026-04-28", "count": 10},
    {"date": "2026-04-29", "count": 32}
  ]
}
```

Prototype 可以每次 302 前 insert 一筆 `qr_scan_events`，analytics 查詢時 `GROUP BY date(scanned_at)`。

Production 需要注意：QR scanner preview、社群平台 crawler、bot、同一人重複刷新，都會讓 scan count 膨脹。之後可以做 dedupe，例如同一 `token + ip_hash + user_agent` 在 5 分鐘內只算一次 unique scan。

---

# 最終建議決策

| 設計點               | 建議                                                                                        |
| ----------------- | ----------------------------------------------------------------------------------------- |
| QR 類型             | Dynamic QR，encode short URL                                                               |
| Token             | Base62 random，prototype 8~10 chars，production 10~12 chars                                 |
| Collision         | DB unique constraint + retry，不覆蓋既有 token                                                  |
| Redirect          | 302 + `Cache-Control: no-store`                                                           |
| Deleted           | public redirect 回 410                                                                     |
| Expired           | public redirect 回 410                                                                     |
| Non-existent      | public redirect 回 404                                                                     |
| URL normalization | 保守 normalization，不任意合併 http/https，不亂排序 query                                              |
| URL security      | whitelist http/https、block dangerous schemes、malicious URL check、rate limit create/update |
| Analytics         | redirect 時記錄 scan event；production 用 queue/background task                                |

一句話總結：**這不是單純產生 QR 圖片，而是一個以 QR code 為入口的 URL shortener service；動態能力、狀態語意、安全檢查、analytics 都應該放在 redirect layer 控制。**
