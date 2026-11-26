# Smart Energy & Power Consumption Monitoring IoT REST API
### Ujian Tengah Semester (UTS) - Pemrograman Web Lanjut

[![Python Version](https://img.shields.io/badge/python-3.10%2B-blue.svg)](https://www.python.org/)
[![Framework](https://img.shields.io/badge/framework-Flask-lightgrey.svg)](https://flask.palletsprojects.com/)
[![ORM](https://img.shields.io/badge/ORM-SQLAlchemy-red.svg)](https://www.sqlalchemy.org/)
[![Architecture](https://img.shields.io/badge/architecture-MVC-green.svg)](#arsitektur-sistem)
[![Tests](https://img.shields.io/badge/tests-15%20passed-brightgreen.svg)](#menjalankan-automated-testing)
[![Release](https://img.shields.io/badge/release-v1.0-orange.svg)](#)

Sistem REST API berbasis **Python Flask** dengan arsitektur **Model-View-Controller (MVC)** dan **ORM Flask-SQLAlchemy** untuk menyelesaikan masalah pemantauan konsumsi daya listrik ruangan/gedung secara *real-time*, kalkulasi estimasi biaya otomatis berdasarkan golongan tarif, serta deteksi dini beban berlebih (*overload*). Proyek ini dibangun untuk memenuhi kriteria Ujian Tengah Semester (UTS) mata kuliah **Pemrograman Web Lanjut**.

---

## Daftar Isi
1. [Latar Belakang & Analisis Masalah](#latar-belakang--analisis-masalah)
2. [Aktor & Target Pengguna](#aktor--target-pengguna)
3. [Fitur Utama Sistem](#fitur-utama-sistem)
4. [Batasan Sistem](#batasan-sistem)
5. [Arsitektur Sistem (MVC)](#arsitektur-sistem)
6. [Entity Relationship Diagram (ERD)](#entity-relationship-diagram-erd)
7. [Instalasi & Konfigurasi](#instalasi--konfigurasi)
8. [Database Migration & Seeding](#database-migration--seeding)
9. [Menjalankan Aplikasi](#menjalankan-aplikasi)
10. [Menjalankan Automated Testing](#menjalankan-automated-testing)
11. [Daftar Endpoint API & Contoh Request-Response](#daftar-endpoint-api--contoh-request-response)
12. [Postman Collection & OpenAPI Docs](#postman-collection--openapi-docs)
13. [Rencana Pengembangan UAS](#rencana-pengembangan-uas)

---

## Latar Belakang & Analisis Masalah
Pengelola gedung operasional, laboratorium komputer, maupun hunian bertingkat sering menghadapi kendala dalam pengelolaan energi listrik:
- **Ketidaktransparanan Konsumsi Daya:** Sulit melacak ruangan mana yang mengalami pemborosan energi harian karena pencatatan meteran masih dilakukan secara manual.
- **Risiko Beban Berlebih (*Overload* & Trip MCB):** Lonjakan penggunaan perangkat elektronik secara bersamaan sering menyebabkan *trip* MCB atau kerusakan perangkat akibat tidak adanya peringatan dini.
- **Keterlambatan Estimasi Biaya:** Pengelola baru mengetahui lonjakan pemakaian listrik di akhir bulan saat tagihan terbit.
- **Potensi Injeksi Data Palsu (*Spoofing*):** Endpoint telemetri tanpa autentikasi perangkat rentan menerima data pembacaan kWh palsu dari pihak yang tidak berwenang.

Sistem ini hadir sebagai **MVP REST API** yang mencatat telemetri kelistrikan dari node IoT secara terstruktur, memvalidasi identitas perangkat dengan SHA-256 token, menghitung estimasi biaya otomatis, serta memicu peringatan *overload* seketika.

---

## Aktor & Target Pengguna
1. **Building / Facility Manager (Admin):** Mengelola konfigurasi golongan tarif listrik (`tariff_configs`), mendaftarkan ruangan beserta batas daya maksimal (`rooms`), dan memantau estimasi biaya energi.
2. **Electrical Technician / Operator:** Memantau riwayat beban daya (`power_readings`), merespons peringatan *overload* kritis, dan menandai insiden selesai (`is_resolved = true`).
3. **IoT Smart Meter Node (Mesin):** Mikrokontroler (misalnya ESP32 + sensor PZEM-004T) yang terpasang di panel ruangan dan mengirimkan data tegangan, arus, daya, serta energi melalui header `X-Device-Token`.

---

## Fitur Utama Sistem
1. **Tariff, Room, & Smart Meter Management (CRUD):** Pengelolaan golongan tarif dasar listrik (Rp/kWh), kapasitas daya aman tiap ruangan (Watt), dan registrasi perangkat *Smart Meter* dengan token autentikasi unik.
2. **Authenticated Telemetry Ingestion & Auto-Cost Calculation:**
   - Verifikasi identitas perangkat melalui header `X-Device-Token` menggunakan perbandingan hash **SHA-256** (`secrets.compare_digest`).
   - Kalkulasi otomatis `estimated_cost` berdasarkan rumus `energy_kwh * rate_per_kwh` sesuai golongan tarif ruangan terkait.
3. **Automated Overload Alerting Engine:**
   - **WARNING:** Terpicu otomatis apabila daya terukur (`power_watt`) mencapai **85% – 100%** dari kapasitas maksimal ruangan (`max_power_watt`).
   - **CRITICAL:** Terpicu otomatis apabila daya terukur melebihi **> 100%** kapasitas maksimal ruangan.
4. **Pencarian, Filter, Sorting, & Pagination:**
   - Pencarian ruangan berdasarkan kode atau nama ruangan (`?q=Kamar`).
   - Filter perangkat berdasarkan status (`?status=active`).
   - Filter alert berdasarkan tingkat bahaya (`?severity=critical`) dan status penyelesaian (`?is_resolved=false`).
   - Sorting (`?sort=desc|asc`) dan pagination standar (`?page=1&per_page=10`) pada data historis pembacaan daya.

---

## Batasan Sistem
- Menggunakan data simulasi telemetri sensor kelistrikan (tegangan, arus, daya aktif, dan energi kumulatif).
- Basis data relasional default adalah SQLite untuk pengembangan lokal, dan kompatibel dengan MySQL/MariaDB maupun PostgreSQL.
- Belum mencakup autentikasi pengguna berbasis JWT (dijadwalkan pada tahap pengembangan UAS).

---

## Arsitektur Sistem
Proyek ini mengimplementasikan pola **Model-View-Controller (MVC)** dengan pemisahan modul per entitas:

```text
smart-energy-iot-api/
├── app/
│   ├── __init__.py                   # Application Factory & Global Error Handlers
│   ├── config.py                     # Konfigurasi Environment (Dev, Test, Prod)
│   ├── models/                       # [MODEL] Skema database ORM SQLAlchemy (5 Tabel)
│   │   ├── __init__.py
│   │   ├── tariff.py                 # Tabel tariff_configs
│   │   ├── room.py                   # Tabel rooms
│   │   ├── smart_meter.py            # Tabel smart_meters
│   │   ├── power_reading.py          # Tabel power_readings
│   │   └── overload_alert.py         # Tabel overload_alerts
│   ├── controllers/                  # [CONTROLLER] Logika bisnis, kalkulasi & alert
│   │   ├── __init__.py
│   │   ├── tariff_controller.py
│   │   ├── room_controller.py
│   │   ├── meter_controller.py
│   │   ├── reading_controller.py
│   │   └── alert_controller.py
│   ├── routes/                       # [VIEW / API ROUTES] Endpoint RESTful (/api/v1)
│   │   ├── __init__.py
│   │   ├── api.py                    # Master Blueprint
│   │   ├── tariff_routes.py
│   │   ├── room_routes.py
│   │   ├── meter_routes.py
│   │   ├── reading_routes.py
│   │   └── alert_routes.py
│   └── utils/                        # Helper Keamanan, Validator & Standar Respon
│       ├── __init__.py
│       ├── security.py               # SHA-256 Token Verification
│       ├── response.py               # Format JSON seragam
│       └── validators.py             # Validasi skema input
├── tests/                            # Automated Test Suite (Pytest)
│   ├── conftest.py
│   ├── test_tariffs_rooms.py
│   ├── test_meters.py
│   ├── test_readings.py
│   └── test_alerts.py
├── scripts/                          # Script inisialisasi & seed data simulasi
│   └── seed_data.py
├── postman/                          # Postman Collection v2.1 siap pakai
│   └── Smart_Energy_IoT_API.postman_collection.json
├── openapi/                          # Spesifikasi OpenAPI 3.0.3
│   └── openapi.json
├── .env.example
├── .gitignore
├── pytest.ini
├── requirements.txt
├── run.py                            # Entry point aplikasi
└── README.md
```

---

## Entity Relationship Diagram (ERD)

Sistem memiliki **5 entitas tabel relasional** yang saling terhubung dengan integritas *Foreign Key*:

```text
+--------------------+       1:N       +------------------------+
|   TARIFF_CONFIGS   | --------------> |         ROOMS          |
| (id, category_code,|                 | (id, tariff_id,        |
|  rate_per_kwh)     |                 |  room_code, max_watt)  |
+--------------------+                 +------------------------+
                                                  | 1:N
                                                  v
+--------------------+       1:N       +------------------------+
|  OVERLOAD_ALERTS   | <-------------- |      SMART_METERS      |
| (id, meter_id,     |                 | (id, room_id,          |
|  reading_id,       |                 |  device_serial,        |
|  severity)         |                 |  token_hash)           |
+--------------------+                 +------------------------+
          ^                                       | 1:N
          | 1:0..1                                v
          |                            +------------------------+
          +--------------------------- |     POWER_READINGS     |
                 (reading_id)          | (id, meter_id, voltage,|
                                       |  current, power_watt,  |
                                       |  energy_kwh, cost)     |
                                       +------------------------+
```

---

## Instalasi & Konfigurasi

### 1. Clone Repository
```bash
git clone [https://github.com/Megantoro12/smart-energy-iot-api.git](https://github.com/Megantoro12/smart-energy-iot-api.git)
cd smart-energy-iot-api
```

### 2. Buat Virtual Environment & Aktivasi
**Windows (PowerShell):**
```powershell
python -m venv .venv
.\.venv\Scripts\Activate.ps1
```

**Linux / macOS:**
```bash
python3 -m venv .venv
source .venv/bin/activate
```

### 3. Instal Dependencies
```bash
pip install -r requirements.txt
```

---

## Database Migration & Seeding

Untuk membuat 5 tabel relasional dan mengisi database dengan data simulasi awal (2 Golongan Tarif, 3 Ruangan, 3 Smart Meter, 4 Log Pembacaan Daya, dan 1 Overload Alert aktif):

```bash
python scripts/seed_data.py
```

Output seeding akan menampilkan token autentikasi perangkat yang siap diuji:
```text
Database dan 5 tabel berhasil diinisialisasi.
Ready Test Smart Meter Tokens:
   [PZEM-KOS-A01] X-Device-Token: token_meter_a01_secret_alpha
   [PZEM-KOS-A02] X-Device-Token: token_meter_a02_secret_beta
   [PZEM-LAB-001] X-Device-Token: token_meter_lab01_secret_gamma
```

---

## Menjalankan Aplikasi

Jalankan server Flask lokal:
```bash
python run.py
```
Server akan aktif di: `http://127.0.0.1:5000`

Uji endpoint health check:
```bash
curl [http://127.0.0.1:5000/api/v1/health](http://127.0.0.1:5000/api/v1/health)
```

---

## Menjalankan Automated Testing

Aplikasi dilengkapi 15 skenario automated test menggunakan `pytest` yang mencakup *happy path*, *validation error*, *device token authentication*, kalkulasi biaya, serta *automated overload alerting*:

```bash
python -m pytest -v
```

Hasil eksekusi:
```text
tests/test_alerts.py::test_filter_and_resolve_overload_alert PASSED      [  6%]
tests/test_meters.py::test_register_smart_meter_success PASSED           [ 13%]
tests/test_meters.py::test_register_meter_invalid_room_404 PASSED        [ 20%]
tests/test_readings.py::test_ingest_reading_normal_and_cost PASSED       [ 26%]
tests/test_readings.py::test_ingest_reading_missing_token_401 PASSED     [ 33%]
tests/test_readings.py::test_ingest_reading_invalid_token_403 PASSED     [ 40%]
tests/test_readings.py::test_ingest_reading_negative_value_400 PASSED    [ 46%]
tests/test_readings.py::test_ingest_reading_triggers_warning PASSED      [ 53%]
tests/test_readings.py::test_ingest_reading_triggers_critical PASSED     [ 60%]
tests/test_readings.py::test_readings_pagination_and_sorting PASSED      [ 66%]
tests/test_tariffs_rooms.py::test_create_tariff_success PASSED           [ 73%]
tests/test_tariffs_rooms.py::test_create_tariff_duplicate_code PASSED    [ 80%]
tests/test_tariffs_rooms.py::test_create_room_success PASSED             [ 86%]
tests/test_tariffs_rooms.py::test_search_and_update_room PASSED          [ 93%]
tests/test_tariffs_rooms.py::test_get_nonexistent_room_404 PASSED        [100%]

============================= 15 passed in 1.58s ==============================
```

---

## Daftar Endpoint API & Contoh Request-Response

Format JSON seragam pada semua endpoint:
```json
{
  "success": true,
  "message": "Deskripsi respon",
  "data": { ... },
  "errors": null,
  "meta": { "page": 1, "per_page": 10, "total_items": 4, "total_pages": 1 }
}
```

### 1. Daftar Endpoint Utama

| Resource | Method | Endpoint | Status Code | Keterangan |
| :--- | :--- | :--- | :--- | :--- |
| **Health** | `GET` | `/api/v1/health` | `200` | Cek status API berjalan. |
| **Tariffs** | `GET`, `POST` | `/api/v1/tariffs` | `200`, `201`, `400`, `409` | List & tambah konfigurasi tarif listrik. |
| **Rooms** | `GET`, `POST` | `/api/v1/rooms` | `200`, `201`, `400`, `404` | List (support `?q=`) & tambah ruangan. |
| **Rooms** | `GET`, `PUT`, `DELETE` | `/api/v1/rooms/<id>` | `200`, `400`, `404` | Detail, ubah kapasitas daya/tarif, dan hapus ruangan. |
| **Smart Meters** | `GET`, `POST` | `/api/v1/meters` | `200`, `201`, `400`, `404` | List (support `?status=`) & registrasi perangkat IoT. |
| **Readings** | `POST` | `/api/v1/readings` | `201`, `400`, `401`, `403` | Input telemetri daya + kalkulasi biaya + auto-alert. |
| **Readings** | `GET` | `/api/v1/readings` | `200` | Riwayat pembacaan (`?meter_id=1&sort=desc&page=1&per_page=10`). |
| **Alerts** | `GET` | `/api/v1/alerts` | `200` | Daftar alert (`?severity=critical&is_resolved=false`). |
| **Alerts** | `PATCH` | `/api/v1/alerts/<id>/resolve` | `200`, `404` | Menandai alert *overload* sudah ditangani. |

### 2. Contoh Ingest Telemetri Daya Listrik (`POST /api/v1/readings`)
- **Headers:**
  - `Content-Type: application/json`
  - `X-Device-Token: token_meter_a01_secret_alpha`
- **Request Body:**
```json
{
  "meter_id": 1,
  "voltage": 219.5,
  "current": 6.4,
  "power_watt": 1404.8,
  "energy_kwh": 16.0
}
```
- **Response Success & Auto-Alert Triggered (`201 Created`):**
```json
{
  "success": true,
  "message": "Data pembacaan daya berhasil direkam.",
  "data": {
    "alert_triggered": true,
    "alert": {
      "id": 2,
      "is_resolved": false,
      "message": "[PZEM-KOS-A01 - KOS-A01] Daya terukur 1404.8W melebihi batas kapasitas 1300.0W",
      "meter_id": 1,
      "reading_id": 5,
      "severity": "critical"
    },
    "reading": {
      "current": 6.4,
      "device_serial": "PZEM-KOS-A01",
      "energy_kwh": 16.0,
      "estimated_cost": 23115.2,
      "id": 5,
      "meter_id": 1,
      "power_watt": 1404.8,
      "voltage": 219.5
    }
  },
  "errors": null,
  "meta": null
}
```

- **Response Gagal Autentikasi Token (`401 Unauthorized` / `403 Forbidden`):**
```json
{
  "success": false,
  "message": "Token perangkat tidak valid (Forbidden).",
  "data": null,
  "errors": null,
  "meta": null
}
```

### 3. Contoh Pagination & Sorting (`GET /api/v1/readings?page=1&per_page=10&sort=desc`)
- **Response (`200 OK`):**
```json
{
  "success": true,
  "message": "Riwayat pembacaan daya berhasil diambil.",
  "data": [
    {
      "id": 4,
      "meter_id": 3,
      "device_serial": "PZEM-LAB-001",
      "voltage": 220.5,
      "current": 8.5,
      "power_watt": 1874.25,
      "energy_kwh": 30.0,
      "estimated_cost": 50985.9,
      "recorded_at": "2026-11-26T13:33:28.137745"
    }
  ],
  "errors": null,
  "meta": {
    "page": 1,
    "per_page": 10,
    "total_items": 4,
    "total_pages": 1
  }
}
```

---

## Postman Collection & OpenAPI Docs
File dokumentasi pengujian manual tersedia di dalam repository:
- **Postman Collection:** `postman/Smart_Energy_IoT_API.postman_collection.json`
- **OpenAPI Specification (Swagger):** `openapi/openapi.json`

Import file collection ke Postman atau Insomnia, lalu jalankan request mulai dari *Health Check* hingga *Resolve Overload Alert*.

---

## Rencana Pengembangan UAS
1. **Autentikasi & Otorisasi Berbasis JWT (JSON Web Token):**
   - Implementasi login pengguna dengan *access token* & *refresh token* serta pembagian hak akses (*Role-Based Access Control*) untuk Admin Gedung dan Teknisi Listrik.
2. **Integrasi Protokol IoT MQTT:**
   - Menghubungkan broker MQTT (Mosquitto/EMQX) agar perangkat mikrokontroler ESP32 + sensor PZEM-004T dapat mengirimkan data pembacaan listrik secara *publish-subscribe* dengan latensi rendah.
3. **Frontend Dashboard & Visualisasi Grafik Energi:**
   - Membangun antarmuka web (React/Vue + Chart.js) untuk menampilkan grafik pemakaian daya harian, akumulasi estimasi tagihan per ruangan, dan notifikasi *overload* secara *real-time*.
4. **Deployment Cloud & CI/CD Pipeline:**
   - Containerization menggunakan Docker dan deployment ke cloud platform dengan database PostgreSQL produksi serta GitHub Actions untuk automated testing otomatis setiap *push*.
5. **Agregasi Laporan Bulanan & Prediksi Beban:**
   - Menambahkan endpoint analitik ringkasan konsumsi energi per bulan dan deteksi anomali lonjakan daya berbasis riwayat historis.