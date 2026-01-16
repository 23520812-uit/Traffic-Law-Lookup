# Tra Cứu Luật Giao Thông Việt Nam

Ứng dụng web tra cứu các quy định xử phạt vi phạm giao thông theo Nghị định 100/2019/NĐ-CP và Nghị định 123/2021/NĐ-CP.

## Tính năng

- Tìm kiếm lỗi vi phạm theo từ khóa
- Lọc theo đối tượng (Xe máy, Ô tô, Xe tải, ...)
- Hiển thị so sánh mức phạt cũ/mới cho các điều khoản sửa đổi
- Giao diện thân thiện, hỗ trợ dark/light mode

## Cài đặt

```bash
# Clone repository
git clone <repository-url>
cd "[TH3] - Nhoms"

# Cài đặt dependencies
pip install -r requirements.txt
```

## Chạy ứng dụng

```bash
cd "Bài làm/Chương trình"
streamlit run app.py
```

Ứng dụng sẽ mở tại `http://localhost:8501`

## Cấu trúc thư mục

```
[TH3] - Nhóm 7/
├── Bài làm/
│   ├── Chương trình/
│   │   └── app.py                              # Streamlit app
│   ├── Dataset/
│   │   ├── oto.csv
│   │   ├── xe_may.csv
│   │   ├── giay_to-chu_xe.csv
│   │   ├── xe_tai-xe_dap.csv
│   │   └── xe_khach-xe_dua-duong_sat-thu_phi.csv
│   ├── TH3 CS214.Q11 - Báo cáo kết quả.docx
│   └── TH3 CS214.Q11 - Báo cáo kỹ thuật.docx
├── Thông tin/
├── Tài liệu tham khảo/
├── requirements.txt
├── .gitignore
└── README.md
```

## Deploy lên Streamlit Cloud

1. Push code lên GitHub
2. Truy cập [share.streamlit.io](https://share.streamlit.io)
3. Chọn repository và file `Bài làm/Chương trình/app.py`
4. Deploy

## Thông tin

- **Môn học:** CS214.Q11 - Biểu diễn tri thức và suy luận
- **Nhóm:** 7 - TH3
- **Trường:** UIT - K18

## Nguồn dữ liệu

- Nghị định 100/2019/NĐ-CP
- Nghị định 123/2021/NĐ-CP (sửa đổi, bổ sung)
