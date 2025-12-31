"""
UI 헬퍼 함수
로고 표시 및 스타일링
"""

from pathlib import Path
import streamlit as st


def load_logo():
    """로고 로드 (캐시 방지)"""
    assets_dir = Path(__file__).parent.parent / "assets"
    
    # 모든 가능한 로고 파일명 패턴
    logo_patterns = [
        "logo.png",
        "logo.jpg",
        "logo.jpeg",
        "logo.svg",
        "logo.gif",
        "logo.png.png",  # 중복 확장자도 지원
        "logo.jpg.jpg",
    ]
    
    # 패턴으로 먼저 찾기
    for pattern in logo_patterns:
        logo_path = assets_dir / pattern
        if logo_path.exists():
            return logo_path
    
    # assets 폴더에서 logo로 시작하는 파일 찾기
    if assets_dir.exists():
        for file in assets_dir.iterdir():
            if file.is_file() and file.name.lower().startswith('logo'):
                # 이미지 파일만
                if file.suffix.lower() in ['.png', '.jpg', '.jpeg', '.svg', '.gif']:
                    return file
    
    return None


def display_logo():
    """로고 표시"""
    logo_path = load_logo()
    if logo_path:
        st.image(str(logo_path), width=200)
    else:
        # 로고가 없을 때 텍스트로 표시
        st.markdown("""
        <div style="text-align: center; padding: 10px;">
            <h2 style="color: #0058A9; margin: 0;">BRING ENGINEERING</h2>
            <p style="color: #666; margin: 5px 0;">TRL OS</p>
        </div>
        """, unsafe_allow_html=True)


def apply_custom_css():
    """커스텀 CSS 적용"""
    st.markdown("""
    <style>
    /* 메인 타이틀 스타일 - 순수 파란색 브랜드 색상 */
    .main-title {
        font-size: 2.5rem;
        font-weight: 700;
        color: #0058A9;  /* 순수 파란색 */
        margin-bottom: 0.5rem;
    }
    
    /* 서브타이틀 스타일 */
    .subtitle {
        font-size: 1.1rem;
        color: #666;
        margin-bottom: 2rem;
    }
    
    /* 카드 스타일 - 순수 파란색 브랜드 색상 */
    .metric-card {
        background: #0058A9;  /* 순수 파란색 */
        padding: 1.5rem;
        border-radius: 10px;
        color: white;
        box-shadow: 0 4px 6px rgba(0, 0, 0, 0.1);
    }
    
    /* 버튼 스타일 - 순수 파란색 브랜드 색상 */
    .stButton>button {
        background-color: #0058A9;  /* 순수 파란색 */
        color: white;
        border-radius: 5px;
        padding: 0.5rem 1.5rem;
        font-weight: 600;
        transition: all 0.3s;
    }
    
    .stButton>button:hover {
        background-color: #1565C0;  /* 조금 더 진한 파란색 */
        transform: translateY(-2px);
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.2);
    }
    
    /* 사이드바 스타일 */
    .css-1d391kg {
        background-color: #F8F9FA;
    }
    
    /* 메뉴 아이템 스타일 */
    .stRadio label {
        font-size: 1rem;
        padding: 0.5rem;
    }
    
    /* 성공 메시지 스타일 */
    .stSuccess {
        border-left: 4px solid #4CAF50;
        padding: 1rem;
        background-color: #E8F5E9;
    }
    
    /* 경고 메시지 스타일 */
    .stWarning {
        border-left: 4px solid #FF9800;
        padding: 1rem;
        background-color: #FFF3E0;
    }
    
    /* 에러 메시지 스타일 */
    .stError {
        border-left: 4px solid #F44336;
        padding: 1rem;
        background-color: #FFEBEE;
    }
    
    /* 파일 업로드 영역 스타일 */
    .uploadedFile {
        border: 2px dashed #0058A9;
        border-radius: 10px;
        padding: 2rem;
        text-align: center;
    }
    
    /* 프로젝트 카드 스타일 */
    .project-card {
        background: white;
        border: 1px solid #E0E0E0;
        border-radius: 8px;
        padding: 1.5rem;
        margin: 1rem 0;
        box-shadow: 0 2px 4px rgba(0, 0, 0, 0.1);
        transition: all 0.3s;
    }
    
    .project-card:hover {
        box-shadow: 0 4px 8px rgba(0, 0, 0, 0.15);
        transform: translateY(-2px);
    }
    
    /* TRL 배지 스타일 - 순수 파란색 브랜드 색상 */
    .trl-badge {
        display: inline-block;
        padding: 0.5rem 1rem;
        border-radius: 20px;
        font-weight: 600;
        font-size: 1.2rem;
        background: #0058A9;  /* 순수 파란색 */
        color: white;
    }
    
    /* 폴더 아이콘 스타일 */
    .folder-icon {
        font-size: 1.5rem;
        margin-right: 0.5rem;
    }
    
    /* 푸터 스타일 */
    footer {
        visibility: hidden;
    }
    
    /* 스크롤바 스타일 */
    ::-webkit-scrollbar {
        width: 8px;
    }
    
    ::-webkit-scrollbar-track {
        background: #f1f1f1;
    }
    
    ::-webkit-scrollbar-thumb {
        background: #888;
        border-radius: 4px;
    }
    
    ::-webkit-scrollbar-thumb:hover {
        background: #555;
    }
    </style>
    """, unsafe_allow_html=True)

