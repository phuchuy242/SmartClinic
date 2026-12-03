# SmartClinic – Hệ thống Đặt lịch Khám bệnh Trực tuyến

## Kiến trúc triển khai (High Availability: 2 Backend Servers + Nginx Load Balancer)
- **smartclinic-lb** (`nginx:1.25-alpine`): Reverse Proxy & Load Balancer (Round-Robin + Passive Health Check), mở cổng `3000:80`.
- **smartclinic-frontend** (`ReactJS + Vite + TailwindCSS + Nginx`): Phục vụ giao diện SPA.
- **smartclinic-backend-1** & **smartclinic-backend-2** (`Django 5 + DRF + Gunicorn`): 2 Application Server chạy song song theo kiến trúc Layered (Presentation → Business Logic → Data Access).
- **smartclinic-db** (`PostgreSQL 15`): Cơ sở dữ liệu quan hệ dùng chung qua Docker Volume `postgres_data`.

## Hướng dẫn chạy bằng Docker Compose
```bash
cp .env.example .env
docker compose up --build -d
```

Truy cập ứng dụng tại: `http://localhost:3000`

### Tài khoản Demo (Mật khẩu: `password123`)
- **Bệnh nhân:** `benhnhan1`
- **Lễ tân:** `letan`
- **Bác sĩ:** `bacsi1`
- **Quản trị viên:** `admin`

### Kiểm tra Load Balancer phân phối tải giữa 2 Server
```bash
curl -i http://localhost:3000/api/health/
```
Mỗi lần gọi sẽ thấy `server` và header `X-Upstream-Server` luân phiên giữa `smartclinic-backend-1` và `smartclinic-backend-2`.
