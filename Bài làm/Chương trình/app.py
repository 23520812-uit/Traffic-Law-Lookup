import streamlit as st
import pandas as pd
from pathlib import Path

# ========== CẤU HÌNH TRANG ==========
st.set_page_config(
    page_title="Tra Cứu Luật Giao Thông Việt Nam",
    layout="wide"
)

# ========== CSS TÙY CHỈNH ==========
st.markdown("""
<style>
    .main-header {
        font-size: 2rem;
        font-weight: 600;
        text-align: center;
        margin-bottom: 0.5rem;
    }
    .sub-header {
        font-size: 1rem;    
        text-align: center;
        margin-bottom: 1.5rem;
        opacity: 0.7;
    }
    .violation-title {
        font-size: 1.1rem;
        font-weight: 600;
        text-transform: uppercase;
        margin-bottom: 0.3rem;
    }
    .legal-ref {
        font-size: 0.85rem;
        opacity: 0.7;
        margin-top: 0.5rem;
    }
</style>
""", unsafe_allow_html=True)

# ========== MAPPING ID PREFIX -> ĐIỀU LUẬT ==========
ID_PREFIX_MAP = {
    'OTO': {'doi_tuong': 'Xe Ô tô', 'dieu': '5'},
    'XM': {'doi_tuong': 'Xe Máy', 'dieu': '6'},
    'TN': {'doi_tuong': 'Xe Máy kéo, Xe chuyên dùng', 'dieu': '7'},
    'MK': {'doi_tuong': 'Máy kéo', 'dieu': '7'},
    'XD': {'doi_tuong': 'Xe Đạp, Xe thô sơ', 'dieu': '8'},
    'DB': {'doi_tuong': 'Người đi bộ', 'dieu': '9'},
    'GT': {'doi_tuong': 'Giấy tờ', 'dieu': '21'},
    'CX': {'doi_tuong': 'Chủ xe', 'dieu': '30'},
    'XT': {'doi_tuong': 'Xe Tải', 'dieu': '24'},
    'XK': {'doi_tuong': 'Xe khách', 'dieu': '23'},
    'DX': {'doi_tuong': 'Đua xe', 'dieu': '34'},
    'DS': {'doi_tuong': 'Đường sắt', 'dieu': '47'},
    'TP': {'doi_tuong': 'Thu phí', 'dieu': '5'},
    'KT': {'doi_tuong': 'Kỹ thuật xe', 'dieu': '16'},
}

# ========== XÁC ĐỊNH ĐƯỜNG DẪN DATASET ==========
def get_dataset_path():
    possible_paths = [
        Path(__file__).parent.parent / "Dataset",
        Path.cwd() / "Dataset",
        Path.cwd().parent / "Dataset",
    ]
    for path in possible_paths:
        if path.exists() and path.is_dir():
            return path
    return None

# ========== HÀM ĐỌC DỮ LIỆU ==========
@st.cache_data
def load_data():
    dataset_path = get_dataset_path()
    if dataset_path is None:
        return pd.DataFrame()
    
    csv_files = list(dataset_path.glob("*.csv"))
    all_data = []
    
    for file in csv_files:
        try:
            df = pd.read_csv(file, encoding='utf-8', quotechar='"', on_bad_lines='skip')
            required_cols = ['ID', 'Doi_Tuong', 'Noi_Dung_Loi']
            if not all(col in df.columns for col in required_cols):
                continue
            df['Nguon'] = file.stem
            all_data.append(df)
        except:
            pass
    
    if all_data:
        main_df = pd.concat(all_data, ignore_index=True)
        main_df = main_df[main_df['Doi_Tuong'].notna() & (main_df['Doi_Tuong'] != '')]
        return main_df
    return pd.DataFrame()

# ========== HÀM PARSE ID ==========
def parse_id_to_law(id_str):
    if not id_str or pd.isna(id_str):
        return None
    
    id_str = str(id_str).strip()
    prefix = None
    for p in ID_PREFIX_MAP.keys():
        if id_str.startswith(p):
            prefix = p
            break
    
    if not prefix:
        return {'dieu': '', 'khoan': '', 'diem': ''}
    
    info = ID_PREFIX_MAP[prefix]
    parts = id_str.split('_')
    
    dieu = info['dieu']
    khoan = ''
    diem = ''
    
    if len(parts) >= 3:
        khoan = parts[2] if parts[2].isdigit() else parts[2]
    if len(parts) >= 4:
        diem = parts[3]
    
    return {'dieu': dieu, 'khoan': khoan, 'diem': diem}

# ========== HÀM LẤY TỪ KHÓA GỢI Ý ==========
@st.cache_data
def get_suggested_keywords(df):
    keywords = []
    for kw in df['Tu_Khoa'].dropna():
        for k in str(kw).split(','):
            k = k.strip()
            if k and len(k) > 1:
                keywords.append(k)
    return list(dict.fromkeys(keywords))[:16]

# ========== HÀM LẤY DANH SÁCH ĐỐI TƯỢNG ==========
@st.cache_data  
def get_doi_tuong_list(df):
    # Lọc bỏ các giá trị không hợp lệ
    invalid_values = {'Doi_Tuong', 'Tất cả', ''}
    unique_list = set(df['Doi_Tuong'].dropna().tolist()) - invalid_values
    return ["Tất cả"] + sorted(list(unique_list))

# ========== HÀM TÌM KIẾM ==========
def search_violations(df, keyword, doi_tuong_filter=None):
    if not keyword.strip():
        return pd.DataFrame()
    
    keyword = keyword.lower().strip()
    mask = (
        df['Noi_Dung_Loi'].fillna('').str.lower().str.contains(keyword, regex=False) |
        df['Tu_Khoa'].fillna('').str.lower().str.contains(keyword, regex=False)
    )
    results = df[mask].copy()
    
    if doi_tuong_filter and doi_tuong_filter != "Tất cả":
        results = results[results['Doi_Tuong'] == doi_tuong_filter]
    return results

# ========== HÀM HIỂN THỊ KẾT QUẢ ==========
def display_result_box(row):
    law_info = parse_id_to_law(row.get('ID'))
    
    # Lấy tên lỗi từ Nhom_Hanh_Vi hoặc tạo từ Noi_Dung_Loi
    nhom_hanh_vi = row.get('Nhom_Hanh_Vi', '')
    noi_dung = row.get('Noi_Dung_Loi', 'N/A')
    
    # Tạo tên lỗi ngắn gọn
    if nhom_hanh_vi and pd.notna(nhom_hanh_vi):
        ten_loi = nhom_hanh_vi.upper()
    else:
        ten_loi = noi_dung[:50].upper() + "..." if len(noi_dung) > 50 else noi_dung.upper()
    
    # Kiểm tra có sửa đổi không
    old_fine = row.get('Muc_Phat_Cu', '')
    new_fine = row.get('Muc_Phat_Moi', '')
    is_modified = (pd.notna(new_fine) and pd.notna(old_fine) and 
                   str(new_fine).strip() != str(old_fine).strip())
    
    # Tạo căn cứ pháp lý
    legal_ref = ""
    if law_info and law_info.get('dieu'):
        legal_parts = []
        if law_info.get('diem'):
            legal_parts.append(f"Điểm {law_info['diem']}")
        if law_info.get('khoan'):
            legal_parts.append(f"Khoản {law_info['khoan']}")
        legal_parts.append(f"Điều {law_info['dieu']}")
        legal_ref = ", ".join(legal_parts) + " - Nghị định 100/2019/NĐ-CP"
    
    # Hiển thị
    with st.container(border=True):
        # Tên lỗi - to và rõ
        st.markdown(f"**LỖI: {ten_loi}**")
        
        # Phương tiện
        st.markdown(f"**Phương tiện:** {row.get('Doi_Tuong', 'N/A')}")
        
        # Hành vi chi tiết
        st.markdown(f"**Hành vi chi tiết:** {noi_dung}")
        
        # Mức phạt
        if is_modified:
            st.markdown(f"**Mức phạt:** {new_fine} VNĐ *(Mức cũ: ~~{old_fine}~~)*")
        else:
            fine_display = old_fine if pd.notna(old_fine) and old_fine else new_fine
            st.markdown(f"**Mức phạt:** {fine_display} VNĐ")
        
        # Hình phạt bổ sung
        hinh_phat = row.get('Hinh_Phat_Bo_Sung', '')
        if pd.notna(hinh_phat) and hinh_phat not in ['', 'Không']:
            st.markdown(f"**Hình phạt bổ sung:** {hinh_phat}")
        
        # Căn cứ pháp lý - làm mờ
        if legal_ref:
            st.caption(f"Căn cứ pháp lý: {legal_ref}")
            if is_modified:
                st.caption("*(Sửa đổi bởi Nghị định 123/2021/NĐ-CP)*")

# ========== GIAO DIỆN CHÍNH ==========
def main():
    st.markdown('<p class="main-header">Tra Cứu Luật Giao Thông Việt Nam</p>', unsafe_allow_html=True)
    st.markdown('<p class="sub-header">Nghị định 100/2019/NĐ-CP và Nghị định 123/2021/NĐ-CP</p>', unsafe_allow_html=True)
    
    df = load_data()
    
    if df.empty:
        st.error("Không thể đọc dữ liệu từ thư mục Dataset!")
        return
    
    # ========== PHẦN TÌM KIẾM ==========
    col1, col2, col3, col4 = st.columns([1, 2, 0.5, 0.5])
    
    with col1:
        doi_tuong_list = get_doi_tuong_list(df)
        selected_doi_tuong = st.selectbox("Chọn đối tượng:", doi_tuong_list)
    
    with col2:
        search_keyword = st.text_input(
            "Nhập từ khóa tìm kiếm:",
            placeholder="Ví dụ: đèn đỏ, nồng độ cồn, mũ bảo hiểm..."
        )
    
    # Tính toán thống kê
    total = len(df)
    modified_count = sum(1 for _, r in df.iterrows() 
                        if pd.notna(r.get('Muc_Phat_Moi')) and pd.notna(r.get('Muc_Phat_Cu')) 
                        and str(r.get('Muc_Phat_Moi')).strip() != str(r.get('Muc_Phat_Cu')).strip())
    
    with col3:
        st.metric("Tổng lỗi", total)
    
    with col4:
        st.metric("Tổng lỗi được sửa đổi theo NĐ123", modified_count)
    
    st.divider()
    
    # ========== HIỂN THỊ KẾT QUẢ ==========
    if search_keyword:
        results = search_violations(df, search_keyword, selected_doi_tuong)
        
        if results.empty:
            st.warning(f"Không tìm thấy kết quả nào cho từ khóa: '{search_keyword}'")
        else:
            st.success(f"Tìm thấy {len(results)} kết quả")
            
            # Sắp xếp: lỗi có sửa đổi lên trước
            def has_modification(row):
                old = row.get('Muc_Phat_Cu')
                new = row.get('Muc_Phat_Moi')
                return pd.notna(new) and pd.notna(old) and str(new).strip() != str(old).strip()
            
            results['has_mod'] = results.apply(has_modification, axis=1)
            results = results.sort_values('has_mod', ascending=False)
            
            for _, row in results.iterrows():
                display_result_box(row)
    else:
        st.subheader("Gợi ý tìm kiếm:")
        suggested_keywords = get_suggested_keywords(df)
        
        cols = st.columns(4)
        for i, kw in enumerate(suggested_keywords):
            with cols[i % 4]:
                st.markdown(f"- {kw}")
        
        st.divider()
        st.caption("Nhóm 7 - TH3 - CS214.Q11 - UIT K18 | Dữ liệu: NĐ 100/2019 và NĐ 123/2021")

if __name__ == "__main__":
    main()
