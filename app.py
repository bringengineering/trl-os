"""
Bring Engineering TRL OS v2.0
- 파일 업로드/다운로드
- 폴더 체계화 및 매뉴얼화
- 자동 파일 생성 및 보완
- 다중 프로젝트 관리
- 역할별 작업 관리
- 정부지원사업 파일 관리
"""

import streamlit as st
from pathlib import Path
import sys
import io

# 프로젝트 루트를 경로에 추가
sys.path.insert(0, str(Path(__file__).parent))

from core.trl_engine import TRLEngine
from core.file_manager import FileManager
from core.project_manager import ProjectManager
from core.checklist_manager import ChecklistManager
from core.document_generator import DocumentGenerator
from core.dashboard_components import (
    render_role_dashboard,
    render_collaboration_dashboard,
    render_researcher_dashboard,
    render_developer_dashboard,
    render_planner_dashboard,
    render_ceo_dashboard
)
from core.trl_guide_viewer import render_trl_guide
from utils.ui_helper import apply_custom_css, display_logo, load_logo


# 페이지 설정
st.set_page_config(
    page_title="Bring Engineering TRL OS v2.0",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 커스텀 CSS 적용
apply_custom_css()

# 세션 상태 초기화
if 'trl_engine' not in st.session_state:
    st.session_state.trl_engine = TRLEngine()
    st.session_state.project_manager = ProjectManager(st.session_state.trl_engine)
    st.session_state.document_generator = DocumentGenerator(st.session_state.trl_engine)

# 사이드바
with st.sidebar:
    # 로고 표시 (캐시 방지를 위해 바이트로 읽어서 표시)
    logo_path = load_logo()
    if logo_path:
        try:
            # 파일 수정 시간을 키로 사용하여 항상 최신 파일 로드
            mtime = logo_path.stat().st_mtime
            logo_key = f"logo_{logo_path.name}_{int(mtime)}"
            
            # 세션 상태에 없거나 파일이 변경되었으면 다시 로드
            if logo_key not in st.session_state or st.session_state.get(f"logo_mtime_{logo_path.name}", 0) != mtime:
                with open(logo_path, 'rb') as f:
                    st.session_state[logo_key] = f.read()
                st.session_state[f"logo_mtime_{logo_path.name}"] = mtime
            
            st.image(st.session_state[logo_key], use_container_width=True)
        except Exception as e:
            # 오류 발생 시 경로로 시도
            try:
                # 파일명에 특수 문자가 있을 수 있으므로 직접 경로 사용
                st.image(str(logo_path), use_container_width=True)
            except Exception as e2:
                st.error(f"로고 로드 오류: {str(e2)}")
                st.info(f"로고 경로: {logo_path}")
        st.markdown("<div style='text-align: center; margin: 10px 0;'><h2 style='color: #0058A9; margin: 0;'>TRL OS v2.0</h2></div>", unsafe_allow_html=True)
    else:
        st.markdown("""
        <div style='text-align: center; padding: 20px;'>
            <h1 style='color: #0058A9; margin: 0; font-size: 2rem;'>BRING ENGINEERING</h1>
            <h2 style='color: #666; margin: 5px 0; font-size: 1.2rem;'>TRL OS v2.0</h2>
            <p style='color: #999; font-size: 0.9rem; margin-top: 10px;'>로고를 assets 폴더에 추가하세요</p>
        </div>
        """, unsafe_allow_html=True)
    st.markdown("---")
    
    # 메뉴를 먼저 표시 (프로젝트가 선택되어 있을 때만)
    # 프로젝트 목록 먼저 가져오기
    projects = st.session_state.project_manager.list_projects()
    project_names = [p['name'] for p in projects] if projects else []
    
    if project_names:
        selected_project = st.selectbox("프로젝트 선택", project_names, key="selected_project")
        project_info = st.session_state.project_manager.get_project(selected_project)
        current_trl = project_info['current_trl'] if project_info else 1.0
    else:
        selected_project = None
        current_trl = 1.0
    
    # 메뉴 선택 (프로젝트가 있을 때만 표시)
    if selected_project:
        menu = st.radio(
            "메뉴 선택",
            [
                "📊 개요",
                "🤝 협업 대시보드",
                "👥 역할별 대시보드",
                "📁 파일 관리",
                "📤 파일 업로드",
                "📥 파일 다운로드",
                "📝 문서 생성",
                "✅ 체크리스트",
                "🏛️ 정부지원사업",
                "⚙️ TRL 규칙 보기"
            ],
            key="menu"
        )
        st.markdown("---")
    else:
        menu = "프로젝트를 선택하세요"
        st.info("먼저 프로젝트를 선택하거나 생성하세요")
        st.markdown("---")
    
    # 프로젝트 관리 (메뉴 아래로 이동)
    st.subheader("프로젝트 관리")
    
    # 새 프로젝트 생성
    with st.expander("➕ 새 프로젝트 생성"):
        new_project_name = st.text_input("프로젝트명", key="new_project_name")
        new_project_desc = st.text_area("프로젝트 설명", key="new_project_desc")
        new_project_trl = st.number_input("초기 TRL", min_value=1.0, max_value=3.0, value=1.0, step=0.5, key="new_project_trl")
        
        if st.button("프로젝트 생성", key="create_project"):
            if new_project_name:
                st.session_state.project_manager.create_project(new_project_name, new_project_desc, new_project_trl)
                st.success(f"프로젝트 '{new_project_name}' 생성 완료!")
                st.rerun()
    
    if selected_project:
        st.markdown("---")
        st.metric("현재 TRL", f"{current_trl}")
        
        # 역할 선택
        st.markdown("---")
        st.subheader("내 역할")
        user_role = st.selectbox(
            "역할 선택",
            ["선임연구원", "개발자", "기획자", "대표"],
            key="user_role"
        )
        
        # TRL 조정 (대표만)
        if user_role == "대표":
            st.markdown("---")
            new_trl = st.number_input("TRL 변경", min_value=1.0, max_value=3.0, value=current_trl, step=0.5, key="change_trl")
            if new_trl != current_trl:
                if st.button("TRL 업데이트"):
                    st.session_state.project_manager.update_project_trl(selected_project, new_trl)
                    st.success(f"TRL이 {new_trl}로 업데이트되었습니다!")
                    st.rerun()

# 메인 콘텐츠 헤더 (진한 파란색 브랜드 색상)
brand_blue = "#0058A9"  # 진한 파란색
st.markdown(f"""
<div style='background: {brand_blue}; padding: 25px 30px; border-radius: 0; margin: -1rem -1rem 2rem -1rem; box-shadow: 0 2px 8px rgba(0,0,0,0.1);'>
    <div style='display: flex; align-items: center; justify-content: space-between;'>
        <div style='display: flex; align-items: center; gap: 20px;'>
            <div style='color: white; font-size: 1.8rem; font-weight: 700;'>Bring Engineering TRL OS v2.0</div>
        </div>
        <div style='color: rgba(255,255,255,0.95); font-size: 1rem;'>유기적 파일 관리 및 협업 운영체계</div>
    </div>
</div>
""", unsafe_allow_html=True)

if not selected_project:
    st.info("👈 사이드바에서 프로젝트를 선택하거나 생성하세요")
    st.markdown("""
    ## 주요 기능
    1. **파일 업로드/다운로드**: 프로젝트 파일을 유기적으로 관리
    2. **폴더 체계화**: 자동으로 체계화된 폴더 구조 생성
    3. **자동 파일 생성**: 부족한 파일 자동 생성 및 보완
    4. **역할별 작업**: 선임연구원/개발자/기획자/대표별 작업 관리
    5. **정부지원사업 관리**: 정부지원사업 파일 분류 및 관리
    """)
else:
    # FileManager 초기화
    file_manager = FileManager(st.session_state.trl_engine, selected_project)
    checklist_manager = ChecklistManager(st.session_state.trl_engine, selected_project)
    
    # TRL 정보
    trl_info = st.session_state.trl_engine.get_trl_info(current_trl)
    
    if menu == "📊 개요":
        # 개요 대시보드 (진한 파란색 브랜드 색상)
        brand_blue = "#0058A9"  # 진한 파란색
        st.markdown(f"""
        <div style='background: {brand_blue}; padding: 2rem; border-radius: 15px; margin-bottom: 2rem; box-shadow: 0 4px 8px rgba(0,0,0,0.15);'>
            <h1 style='color: white; margin: 0; font-size: 2.5rem; font-weight: 700;'>📊 개요</h1>
            <p style='color: rgba(255,255,255,0.95); margin: 10px 0 0 0; font-size: 1.1rem;'>프로젝트 전체 현황을 한눈에 확인하세요</p>
        </div>
        """, unsafe_allow_html=True)
        
        # 현재 TRL 단계 (원형 차트)
        col_main1, col_main2, col_main3 = st.columns([2, 1, 1])
        
        with col_main1:
            st.markdown("### 현재 TRL 단계")
            trl_progress = int((current_trl / 3.0) * 100) if current_trl <= 3.0 else 100
            st.markdown(f"""
            <div style='background: white; padding: 40px; border-radius: 15px; box-shadow: 0 4px 6px rgba(0,0,0,0.1); text-align: center;'>
                <div style='position: relative; display: inline-block;'>
                    <svg width='200' height='200' style='transform: rotate(-90deg);'>
                        <circle cx='100' cy='100' r='80' fill='none' stroke='#f0f0f0' stroke-width='20'/>
                        <circle cx='100' cy='100' r='80' fill='none' stroke='#0058A9' stroke-width='20' 
                                stroke-dasharray='{2 * 3.14159 * 80 * trl_progress / 100} {2 * 3.14159 * 80}' 
                                stroke-linecap='round'/>
                    </svg>
                    <div style='position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%);'>
                        <div style='font-size: 3rem; font-weight: 700; color: #0058A9;'>{current_trl}</div>
                        <div style='color: #666; font-size: 1rem;'>TRL</div>
                    </div>
                </div>
                <div style='margin-top: 20px; font-size: 1.2rem; font-weight: 600; color: #333;'>{trl_info.get('name', '') if trl_info else ''}</div>
            </div>
            """, unsafe_allow_html=True)
        
        with col_main2:
            st.markdown("### 빠른 통계")
            stats = [
                {"label": "활성 프로젝트", "value": "12", "color": "#0058A9"},
                {"label": "완료율", "value": "85%", "color": "#4CAF50"},
                {"label": "보류 중 작업", "value": "7", "color": "#FF9800"},
            ]
            
            for stat in stats:
                st.markdown(f"""
                <div style='background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin-bottom: 15px;'>
                    <div style='color: #666; font-size: 0.9rem; margin-bottom: 10px;'>{stat['label']}</div>
                    <div style='font-size: 2rem; font-weight: 700; color: {stat['color']};'>{stat['value']}</div>
                    <div style='background: #f0f0f0; height: 6px; border-radius: 3px; margin-top: 10px;'>
                        <div style='background: {stat['color']}; height: 6px; width: 70%; border-radius: 3px;'></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        
        with col_main3:
            st.markdown("### 다음 액션")
            next_actions = [
                {"title": "TRL 2 초기 테스트 준비", "status": "진행중", "progress": 50},
                {"title": "문서 검토 요청", "status": "대기", "progress": 0},
                {"title": "예산 승인 요청", "status": "대기", "progress": 0},
            ]
            
            for action in next_actions:
                status_color = "#FF9800" if action['status'] == "진행중" else "#999"
                st.markdown(f"""
                <div style='background: white; padding: 15px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin-bottom: 15px;'>
                    <div style='font-weight: 600; margin-bottom: 10px;'>{action['title']}</div>
                    <div style='color: {status_color}; font-size: 0.9rem; margin-bottom: 10px;'>{action['status']}</div>
                    <div style='background: #f0f0f0; height: 6px; border-radius: 3px;'>
                        <div style='background: {status_color}; height: 6px; width: {action['progress']}%; border-radius: 3px;'></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # 프로젝트 진행률 차트
        col_chart1, col_chart2 = st.columns(2)
        
        with col_chart1:
            st.markdown("### 프로젝트 진행률")
            st.markdown("""
            <div style='background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'>
                <div style='height: 200px; display: flex; align-items: flex-end; gap: 20px;'>
                    <div style='flex: 1; display: flex; flex-direction: column; align-items: center;'>
                        <div style='background: #0058A9; width: 100%; height: 60%; border-radius: 5px 5px 0 0;'></div>
                        <div style='margin-top: 10px; font-size: 0.9rem; color: #666;'>1분기</div>
                    </div>
                    <div style='flex: 1; display: flex; flex-direction: column; align-items: center;'>
                        <div style='background: linear-gradient(180deg, #4CAF50 0%, #2E7D32 100%); width: 100%; height: 80%; border-radius: 5px 5px 0 0;'></div>
                        <div style='margin-top: 10px; font-size: 0.9rem; color: #666;'>2분기</div>
                    </div>
                    <div style='flex: 1; display: flex; flex-direction: column; align-items: center;'>
                        <div style='background: linear-gradient(180deg, #FF9800 0%, #F57C00 100%); width: 100%; height: 70%; border-radius: 5px 5px 0 0;'></div>
                        <div style='margin-top: 10px; font-size: 0.9rem; color: #666;'>3분기</div>
                    </div>
                    <div style='flex: 1; display: flex; flex-direction: column; align-items: center;'>
                        <div style='background: linear-gradient(180deg, #9C27B0 0%, #7B1FA2 100%); width: 100%; height: 90%; border-radius: 5px 5px 0 0;'></div>
                        <div style='margin-top: 10px; font-size: 0.9rem; color: #666;'>4분기</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        with col_chart2:
            st.markdown("### TRL 단계별 평균 달성 시간")
            st.markdown("""
            <div style='background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'>
                <div style='height: 200px; position: relative;'>
                    <svg width='100%' height='200' style='overflow: visible;'>
                        <polyline points='20,180 60,150 100,120 140,100 180,80' 
                                  fill='none' stroke='#0058A9' stroke-width='3'/>
                        <circle cx='20' cy='180' r='5' fill='#0058A9'/>
                        <circle cx='60' cy='150' r='5' fill='#0058A9'/>
                        <circle cx='100' cy='120' r='5' fill='#0058A9'/>
                        <circle cx='140' cy='100' r='5' fill='#0058A9'/>
                        <circle cx='180' cy='80' r='5' fill='#0058A9'/>
                    </svg>
                    <div style='position: absolute; bottom: 0; left: 0; right: 0; display: flex; justify-content: space-around; font-size: 0.8rem; color: #666;'>
                        <span>TRL 1</span>
                        <span>TRL 2</span>
                        <span>TRL 3</span>
                        <span>TRL 4</span>
                        <span>TRL 5</span>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # 최근 활동
        st.markdown("---")
        st.markdown("### 최근 활동")
        activities = [
            {"user": "Project Alpha", "action": "이전 작업을 완료했습니다", "time": "1시간 전"},
            {"user": "Project Alpha", "action": "보류 중인 프로젝트를 완료했습니다", "time": "1시간 전"},
        ]
        
        for activity in activities:
            st.markdown(f"""
            <div style='background: white; padding: 15px; border-radius: 8px; margin-bottom: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'>
                <div style='display: flex; align-items: center; gap: 10px;'>
                    <div style='width: 40px; height: 40px; background: #0058A9; border-radius: 50%; display: flex; align-items: center; justify-content: center; color: white; font-weight: 600;'>{activity['user'][0]}</div>
                    <div style='flex: 1;'>
                        <div style='font-weight: 600;'>{activity['user']}</div>
                        <div style='color: #666; font-size: 0.9rem;'>{activity['action']}</div>
                    </div>
                    <div style='color: #999; font-size: 0.8rem;'>{activity['time']}</div>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    elif menu == "🤝 협업 대시보드":
        render_collaboration_dashboard(selected_project, current_trl, checklist_manager, st.session_state.trl_engine)
    
    elif menu == "👥 역할별 대시보드":
        render_role_dashboard(user_role, current_trl, selected_project, st.session_state.trl_engine, file_manager, checklist_manager)
    
    elif menu == "📊 대시보드":
        # 헤더
        st.markdown(f"""
        <div style='background: #0058A9; padding: 2rem; border-radius: 10px; margin-bottom: 2rem; box-shadow: 0 4px 8px rgba(0,0,0,0.15);'>
            <h1 style='color: white; margin: 0; font-size: 2.5rem; font-weight: 700;'>📊 {selected_project} 대시보드</h1>
            <p style='color: rgba(255,255,255,0.95); margin: 10px 0 0 0; font-size: 1.1rem;'>프로젝트 현황을 한눈에 확인하세요</p>
        </div>
        """, unsafe_allow_html=True)
        
        if trl_info:
            # TRL 메트릭 카드
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.markdown(f"""
                <div style='background: #0058A9; padding: 1.5rem; border-radius: 10px; text-align: center; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);'>
                    <p style='margin: 0; font-size: 0.9rem; opacity: 0.9;'>현재 TRL</p>
                    <h2 style='margin: 10px 0; font-size: 3rem; font-weight: 700;'>{current_trl}</h2>
                </div>
                """, unsafe_allow_html=True)
            with col2:
                next_target = st.session_state.trl_engine.get_next_target(current_trl)
                target_text = f"TRL {next_target}" if next_target else "최종 단계"
                st.markdown(f"""
                <div style='background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); padding: 1.5rem; border-radius: 10px; text-align: center; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);'>
                    <p style='margin: 0; font-size: 0.9rem; opacity: 0.9;'>다음 목표</p>
                    <h2 style='margin: 10px 0; font-size: 2rem; font-weight: 700;'>{target_text}</h2>
                </div>
                """, unsafe_allow_html=True)
            with col3:
                st.markdown(f"""
                <div style='background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); padding: 1.5rem; border-radius: 10px; text-align: center; color: white; box-shadow: 0 4px 6px rgba(0,0,0,0.1);'>
                    <p style='margin: 0; font-size: 0.9rem; opacity: 0.9;'>TRL 단계</p>
                    <h2 style='margin: 10px 0; font-size: 1.3rem; font-weight: 700;'>{trl_info.get('name', '')}</h2>
                </div>
                """, unsafe_allow_html=True)
            
            st.markdown("---")
            
            # TRL 설명
            st.subheader("현재 TRL 단계 설명")
            st.info(trl_info.get('description', ''))
            
            # 허용/금지 활동
            col1, col2 = st.columns(2)
            
            with col1:
                st.subheader("✅ 허용 활동")
                allowed = st.session_state.trl_engine.get_allowed_activities(current_trl)
                for activity in allowed:
                    st.success(f"• {activity}")
            
            with col2:
                st.subheader("❌ 금지 활동")
                prohibited = st.session_state.trl_engine.get_prohibited_activities(current_trl)
                for activity in prohibited:
                    st.error(f"• {activity}")
            
            # 필수 파일
            st.subheader("📄 필수 파일")
            required_files = st.session_state.trl_engine.get_required_files(current_trl)
            for file_name in required_files:
                st.write(f"• {file_name}")
            
            # 자동 파일 생성 버튼
            st.markdown("---")
            col1, col2 = st.columns([3, 1])
            with col1:
                st.markdown("### 🔧 자동 파일 생성")
                st.caption("부족한 필수 파일을 자동으로 생성합니다")
            with col2:
                if st.button("🔧 파일 생성", type="primary", use_container_width=True):
                    created = file_manager.check_missing_files(current_trl)
                    if created:
                        st.success(f"✅ {len(created)}개 파일이 자동 생성되었습니다!")
                        for file_info in created:
                            st.write(f"  - {file_info['name']}")
                    else:
                        st.info("모든 필수 파일이 이미 존재합니다.")
    
    elif menu == "📁 파일 관리":
        st.markdown("""
        <div style='background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); padding: 2rem; border-radius: 15px; margin-bottom: 2rem;'>
            <div style='display: flex; justify-content: space-between; align-items: center;'>
                <div>
                    <h1 style='color: white; margin: 0; font-size: 2.5rem;'>📁 파일 관리</h1>
                    <p style='color: rgba(255,255,255,0.9); margin: 10px 0 0 0; font-size: 1.1rem;'>체계화된 폴더 구조로 파일을 관리하세요</p>
                </div>
                <div style='background: white; color: #0058A9; padding: 12px 24px; border-radius: 8px; font-weight: 600; cursor: pointer;'>🔧 자동 생성</div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        col_file1, col_file2, col_file3 = st.columns([1, 3, 1])
        
        with col_file1:
            st.markdown("### 📂 폴더")
            folder_options_display = [
                "Research (연구자료)",
                "Development",
                "Testing",
                "Documentation",
                "Government Projects (정부사업 문서)",
            ]
            
            selected_folder_display = st.radio("폴더 선택", folder_options_display, key="file_folder_radio")
            
            # 실제 폴더 매핑
            folder_mapping = {
                "Research (연구자료)": "01_TRL_관리",
                "Development": "03_소프트웨어_개발",
                "Testing": "03_소프트웨어_개발/03_테스트",
                "Documentation": "06_협업_자료",
                "Government Projects (정부사업 문서)": "02_정부지원사업",
            }
            selected_folder = folder_mapping.get(selected_folder_display, "")
        
        with col_file2:
            # 검색 및 필터
            col_search1, col_search2 = st.columns([3, 1])
            with col_search1:
                search_query = st.text_input("🔍 검색", placeholder="파일 검색...", key="file_search")
            with col_search2:
                view_mode = st.selectbox("보기", ["그리드", "리스트"], key="file_view_mode")
            
            # 파일 타입 필터
            file_types = ["Research", "Development", "Testing", "Documentation", "Government Projects"]
            selected_types = st.multiselect("파일 타입", file_types, default=file_types, key="file_types")
            
            # 파일 목록 조회
            files = file_manager.list_files(selected_folder)
            
            if files:
                if view_mode == "그리드":
                    # 그리드 뷰
                    cols = st.columns(4)
                    for idx, file_info in enumerate(files[:12]):  # 최대 12개만 표시
                        with cols[idx % 4]:
                            # 파일 타입별 색상
                            file_ext = Path(file_info['name']).suffix.lower()
                            if file_ext == '.pdf':
                                file_color = "#F44336"
                            elif file_ext in ['.doc', '.docx']:
                                file_color = "#2196F3"
                            elif file_ext in ['.xls', '.xlsx']:
                                file_color = "#4CAF50"
                            else:
                                file_color = "#999"
                            
                            # 상태 태그
                            status = "자동 생성" if "TRL" in file_info['name'] else "완료"
                            status_color = "#0058A9" if status == "자동 생성" else "#4CAF50"
                            
                            st.markdown(f"""
                            <div style='background: white; padding: 15px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin-bottom: 15px; cursor: pointer;'>
                                <div style='width: 100%; height: 120px; background: {file_color}; border-radius: 8px; display: flex; align-items: center; justify-content: center; margin-bottom: 10px;'>
                                    <span style='font-size: 3rem;'>📄</span>
                                </div>
                                <div style='font-weight: 600; font-size: 0.9rem; margin-bottom: 5px; overflow: hidden; text-overflow: ellipsis; white-space: nowrap;'>{file_info['name']}</div>
                                <div style='color: #666; font-size: 0.8rem; margin-bottom: 5px;'>{file_info['modified'].split()[0] if ' ' in file_info['modified'] else file_info['modified']}</div>
                                <div style='background: {status_color}; color: white; padding: 4px 8px; border-radius: 4px; font-size: 0.75rem; display: inline-block;'>{status}</div>
                            </div>
                            """, unsafe_allow_html=True)
                else:
                    # 리스트 뷰
                    for file_info in files:
                        file_ext = Path(file_info['name']).suffix.lower()
                        if file_ext == '.pdf':
                            file_color = "#F44336"
                        elif file_ext in ['.doc', '.docx']:
                            file_color = "#2196F3"
                        elif file_ext in ['.xls', '.xlsx']:
                            file_color = "#4CAF50"
                        else:
                            file_color = "#999"
                        
                        status = "자동 생성" if "TRL" in file_info['name'] else "완료"
                        status_color = "#0058A9" if status == "자동 생성" else "#4CAF50"
                        
                        st.markdown(f"""
                        <div style='background: white; padding: 15px; border-radius: 8px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin-bottom: 10px;'>
                            <div style='display: flex; align-items: center; gap: 15px;'>
                                <div style='width: 50px; height: 50px; background: {file_color}; border-radius: 8px; display: flex; align-items: center; justify-content: center; color: white; font-size: 1.5rem;'>📄</div>
                                <div style='flex: 1;'>
                                    <div style='font-weight: 600; margin-bottom: 5px;'>{file_info['name']}</div>
                                    <div style='color: #666; font-size: 0.9rem;'>{file_info['folder']} • {file_info['size']:,} bytes • {file_info['modified']}</div>
                                </div>
                                <div style='background: {status_color}; color: white; padding: 6px 12px; border-radius: 4px; font-size: 0.85rem;'>{status}</div>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
            else:
                st.info("파일이 없습니다. 파일을 업로드하거나 자동 생성을 사용하세요.")
        
        with col_file3:
            st.markdown("### 📄 파일 상세")
            if files:
                selected_file_name = st.selectbox("파일 선택", [f['name'] for f in files], key="file_detail_select")
                selected_file = next((f for f in files if f['name'] == selected_file_name), None)
                
                if selected_file:
                    file_ext = Path(selected_file['name']).suffix.lower()
                    if file_ext == '.pdf':
                        file_color = "#F44336"
                    elif file_ext in ['.doc', '.docx']:
                        file_color = "#2196F3"
                    elif file_ext in ['.xls', '.xlsx']:
                        file_color = "#4CAF50"
                    else:
                        file_color = "#999"
                    
                    st.markdown(f"""
                    <div style='background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'>
                        <div style='width: 100%; height: 200px; background: {file_color}; border-radius: 8px; display: flex; align-items: center; justify-content: center; margin-bottom: 15px;'>
                            <span style='font-size: 5rem; color: white;'>📄</span>
                        </div>
                        <div style='font-weight: 600; font-size: 1.1rem; margin-bottom: 15px;'>{selected_file['name']}</div>
                        <div style='color: #666; font-size: 0.9rem; margin-bottom: 10px;'>완료일: {selected_file['modified'].split()[0] if ' ' in selected_file['modified'] else selected_file['modified']}</div>
                        <div style='display: flex; gap: 5px; margin-bottom: 15px;'>
                            <span style='background: #0058A9; color: white; padding: 4px 8px; border-radius: 4px; font-size: 0.75rem;'>자동 생성</span>
                            <span style='background: #4CAF50; color: white; padding: 4px 8px; border-radius: 4px; font-size: 0.75rem;'>완료</span>
                        </div>
                        <div style='border-top: 1px solid #e0e0e0; padding-top: 15px; margin-top: 15px;'>
                            <div style='color: #666; font-size: 0.9rem; margin-bottom: 5px;'>파일명: {selected_file['name']}</div>
                            <div style='color: #666; font-size: 0.9rem; margin-bottom: 5px;'>상태: 자동 생성</div>
                            <div style='color: #666; font-size: 0.9rem; margin-bottom: 5px;'>생성일: {selected_file['modified']}</div>
                            <div style='color: #666; font-size: 0.9rem;'>크기: {selected_file['size']:,} bytes</div>
                        </div>
                    </div>
                    """, unsafe_allow_html=True)
            else:
                st.info("파일을 선택하세요")
    
    elif menu == "📤 파일 업로드":
        st.markdown("""
        <div style='background: #0058A9; padding: 2rem; border-radius: 10px; margin-bottom: 2rem; box-shadow: 0 4px 8px rgba(0,0,0,0.15);'>
            <h1 style='color: white; margin: 0; font-size: 2.5rem; font-weight: 700;'>📤 파일 업로드</h1>
            <p style='color: rgba(255,255,255,0.95); margin: 10px 0 0 0; font-size: 1.1rem;'>프로젝트 파일을 체계적으로 관리하세요</p>
        </div>
        """, unsafe_allow_html=True)
        
        uploaded_file = st.file_uploader("📎 파일을 선택하거나 드래그하세요", type=None, key="upload_file", help="모든 파일 형식 지원")
        
        if uploaded_file:
            col1, col2 = st.columns(2)
            
            with col1:
                target_folder = st.selectbox(
                    "저장할 폴더",
                    [
                        "01_TRL_관리/01_TRL별_보고서",
                        "02_정부지원사업/01_사업계획서",
                        "02_정부지원사업/02_중간보고서",
                        "02_정부지원사업/03_최종보고서",
                        "02_정부지원사업/04_예산_및_정산",
                        "02_정부지원사업/05_공문_및_협조요청",
                        "03_소프트웨어_개발/01_알고리즘",
                        "03_소프트웨어_개발/02_코드",
                        "03_소프트웨어_개발/03_테스트",
                        "04_하드웨어_개발/01_설계도면",
                        "05_토목_지식/01_재난_관련_자료",
                        "06_협업_자료/01_회의록"
                    ],
                    key="upload_folder"
                )
            
            with col2:
                upload_trl = st.number_input("TRL (선택사항)", min_value=1.0, max_value=3.0, value=None, step=0.5, key="upload_trl")
            
            if st.button("📤 업로드", type="primary"):
                file_data = uploaded_file.read()
                file_path = file_manager.upload_file(file_data, uploaded_file.name, target_folder, upload_trl)
                st.success(f"✅ 파일이 업로드되었습니다!")
                st.code(str(file_path))
    
    elif menu == "📥 파일 다운로드":
        st.markdown("""
        <div style='background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); padding: 2rem; border-radius: 10px; margin-bottom: 2rem;'>
            <h1 style='color: white; margin: 0; font-size: 2.5rem;'>📥 파일 다운로드</h1>
            <p style='color: rgba(255,255,255,0.9); margin: 10px 0 0 0; font-size: 1.1rem;'>업로드된 파일을 다운로드하세요</p>
        </div>
        """, unsafe_allow_html=True)
        
        # 파일 목록에서 선택
        st.subheader("파일 선택")
        folder_for_download = st.selectbox("폴더 선택", folder_options, key="download_folder")
        
        if folder_for_download:
            files = file_manager.list_files(folder_for_download)
            if files:
                file_names = [f"{f['name']} ({f['folder']})" for f in files]
                selected_file_display = st.selectbox("파일 선택", file_names, key="download_file_select")
                
                if selected_file_display and st.button("📥 다운로드", type="primary"):
                    # 파일명 추출
                    selected_file_name = selected_file_display.split(" (")[0]
                    selected_file_folder = selected_file_display.split(" (")[1].rstrip(")")
                    
                    # 파일 찾기
                    for file_info in files:
                        if file_info['name'] == selected_file_name and file_info['folder'] == selected_file_folder:
                            try:
                                file_data, file_name = file_manager.download_file(file_info['path'])
                                st.download_button(
                                    "💾 다운로드",
                                    file_data,
                                    file_name=file_name,
                                    mime="application/octet-stream"
                                )
                            except FileNotFoundError as e:
                                st.error(str(e))
                            break
            else:
                st.info("파일이 없습니다.")
        else:
            # 직접 경로 입력
            file_path = st.text_input("파일 경로 (상대 경로)", key="download_path_direct")
            if file_path and st.button("📥 다운로드", type="primary"):
                try:
                    file_data, file_name = file_manager.download_file(file_path)
                    st.download_button(
                        "💾 다운로드",
                        file_data,
                        file_name=file_name,
                        mime="application/octet-stream"
                    )
                except FileNotFoundError as e:
                    st.error(str(e))
    
    elif menu == "📝 문서 생성":
        st.markdown("""
        <div style='background: linear-gradient(135deg, #a8edea 0%, #fed6e3 100%); padding: 2rem; border-radius: 10px; margin-bottom: 2rem;'>
            <h1 style='color: #333; margin: 0; font-size: 2.5rem;'>📝 문서 자동 생성</h1>
            <p style='color: #666; margin: 10px 0 0 0; font-size: 1.1rem;'>필요한 문서를 자동으로 생성하세요</p>
        </div>
        """, unsafe_allow_html=True)
        
        doc_type = st.selectbox(
            "문서 유형 선택",
            ["PoC 보고서", "사업계획서", "공문 문구", "예산 변경 요청서"],
            key="doc_type"
        )
        
        st.markdown("---")
        
        if doc_type == "PoC 보고서":
            st.subheader("PoC 보고서 생성")
            
            poc_purpose = st.text_area("PoC 목적", key="poc_purpose")
            experiment_env = st.text_area("실험 환경", key="experiment_env")
            experiment_results = st.text_area("실험 결과", key="experiment_results")
            performance_metrics = st.text_area("성능 지표", key="performance_metrics")
            future_plan = st.text_area("향후 계획", key="future_plan")
            conclusion = st.text_area("결론", key="conclusion")
            author = st.text_input("작성자", key="author")
            reviewer = st.text_input("검토자", key="reviewer")
            
            project_info = {
                'poc_purpose': poc_purpose,
                'experiment_env': experiment_env,
                'experiment_results': experiment_results,
                'performance_metrics': performance_metrics,
                'future_plan': future_plan,
                'conclusion': conclusion,
                'author': author,
                'reviewer': reviewer
            }
            
            if st.button("📝 PoC 보고서 생성", type="primary"):
                report = st.session_state.document_generator.generate_poc_report(
                    selected_project, current_trl, project_info
                )
                st.markdown("---")
                st.markdown(report)
                st.download_button(
                    "📥 다운로드",
                    report,
                    file_name=f"{selected_project}_PoC_보고서.md",
                    mime="text/markdown"
                )
    
    elif menu == "✅ 체크리스트":
        st.markdown("""
        <div style='background: linear-gradient(135deg, #fa709a 0%, #fee140 100%); padding: 2rem; border-radius: 10px; margin-bottom: 2rem;'>
            <h1 style='color: white; margin: 0; font-size: 2.5rem;'>✅ TRL 체크리스트</h1>
            <p style='color: rgba(255,255,255,0.9); margin: 10px 0 0 0; font-size: 1.1rem;'>진척도를 확인하고 다음 단계로 진행하세요</p>
        </div>
        """, unsafe_allow_html=True)
        
        checklist = checklist_manager.get_checklist(current_trl)
        progress = checklist_manager.get_progress(current_trl)
        
        # 진척도 표시
        col1, col2 = st.columns(2)
        with col1:
            st.markdown(f"""
            <div style='background: white; padding: 1.5rem; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); border-left: 4px solid #4CAF50;'>
                <h3 style='margin: 0 0 10px 0; color: #333;'>전체 진척도</h3>
                <h2 style='margin: 0; color: #4CAF50; font-size: 2.5rem;'>{progress['progress_percent']}%</h2>
            </div>
            """, unsafe_allow_html=True)
            st.progress(progress['progress_percent'] / 100)
        with col2:
            st.markdown(f"""
            <div style='background: white; padding: 1.5rem; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); border-left: 4px solid #FF9800;'>
                <h3 style='margin: 0 0 10px 0; color: #333;'>필수 항목 진척도</h3>
                <h2 style='margin: 0; color: #FF9800; font-size: 2.5rem;'>{progress['required_progress_percent']}%</h2>
            </div>
            """, unsafe_allow_html=True)
            st.progress(progress['required_progress_percent'] / 100)
        
        st.markdown("---")
        
        # 체크리스트 항목
        st.subheader("체크리스트 항목")
        
        categories = {}
        for item in checklist:
            category = item.get('category', '기타')
            if category not in categories:
                categories[category] = []
            categories[category].append(item)
        
        for category, items in categories.items():
            with st.expander(f"📋 {category} ({len(items)}개)"):
                for item in items:
                    completed = st.checkbox(
                        item['item'],
                        value=item['completed'],
                        key=f"check_{item['id']}"
                    )
                    if completed != item['completed']:
                        checklist_manager.update_item(current_trl, item['id'], completed)
                        st.rerun()
                    
                    if item.get('required', False):
                        st.caption("⚠️ 필수 항목")
        
        # 다음 단계 진행 가능 여부
        st.markdown("---")
        can_proceed, message = checklist_manager.can_proceed_to_next(current_trl)
        if can_proceed:
            st.success(f"✅ {message}")
        else:
            st.warning(f"⚠️ {message}")
    
    elif menu == "👥 역할별 작업":
        role_colors = {
            "선임연구원": "#0058A9",
            "개발자": "linear-gradient(135deg, #f093fb 0%, #f5576c 100%)",
            "기획자": "linear-gradient(135deg, #4facfe 0%, #00f2fe 100%)",
            "대표": "linear-gradient(135deg, #fa709a 0%, #fee140 100%)"
        }
        color = role_colors.get(user_role, "#0058A9")
        
        st.markdown(f"""
        <div style='background: {color}; padding: 2rem; border-radius: 10px; margin-bottom: 2rem;'>
            <h1 style='color: white; margin: 0; font-size: 2.5rem;'>👥 {user_role} 작업</h1>
            <p style='color: rgba(255,255,255,0.9); margin: 10px 0 0 0; font-size: 1.1rem;'>역할별 작업 목록을 확인하세요</p>
        </div>
        """, unsafe_allow_html=True)
        
        tasks = st.session_state.project_manager.get_role_tasks(user_role, current_trl)
        
        if tasks:
            st.subheader("내 작업 목록")
            for i, task in enumerate(tasks, 1):
                with st.expander(f"📌 작업 {i}: {task.get('type', '작업')}"):
                    st.write(f"**우선순위**: {task.get('priority', 'medium')}")
                    if 'description' in task:
                        st.write(f"**설명**: {task['description']}")
                    if 'file' in task:
                        st.write(f"**파일**: {task['file']}")
                    if 'activity' in task:
                        st.write(f"**활동**: {task['activity']}")
        else:
            st.info(f"{user_role} 역할에 대한 작업이 없습니다.")
    
    elif menu == "🏛️ 정부지원사업":
        st.markdown("""
        <div style='background: linear-gradient(135deg, #30cfd0 0%, #330867 100%); padding: 2rem; border-radius: 10px; margin-bottom: 2rem;'>
            <h1 style='color: white; margin: 0; font-size: 2.5rem;'>🏛️ 정부지원사업 파일 관리</h1>
            <p style='color: rgba(255,255,255,0.9); margin: 10px 0 0 0; font-size: 1.1rem;'>정부지원사업 관련 파일을 체계적으로 관리합니다</p>
        </div>
        """, unsafe_allow_html=True)
        
        gov_folder = "02_정부지원사업"
        files = file_manager.list_files(gov_folder)
        
        if files:
            st.subheader("정부지원사업 파일 목록")
            for file_info in files:
                with st.expander(f"📄 {file_info['name']}"):
                    st.write(f"**폴더**: {file_info['folder']}")
                    st.write(f"**크기**: {file_info['size']:,} bytes")
                    st.write(f"**수정일**: {file_info['modified']}")
        else:
            st.info("정부지원사업 파일이 없습니다.")
        
        st.markdown("---")
        st.subheader("정부지원사업 폴더 구조")
        st.write("""
        - **01_사업계획서**: 사업 계획서 및 제안서
        - **02_중간보고서**: 중간 보고서
        - **03_최종보고서**: 최종 보고서
        - **04_예산_및_정산**: 예산 관련 문서
        - **05_공문_및_협조요청**: 공문 및 협조 요청서
        - **06_계약서류**: 계약 관련 서류
        """)
    
    elif menu == "⚙️ TRL 규칙 보기":
        # TRL 단계별 가이드 렌더링
        render_trl_guide(st.session_state.trl_engine, current_trl, selected_project)

# 푸터
st.markdown("---")
st.markdown("""
<div style='text-align: center; padding: 20px; background: #F5F5F5; border-radius: 10px; margin-top: 3rem;'>
    <p style='margin: 0; color: #666; font-size: 0.9rem;'>
        <strong>Bring Engineering TRL OS v2.0</strong> | 유기적 파일 관리 및 협업 시스템
    </p>
    <p style='margin: 5px 0 0 0; color: #999; font-size: 0.8rem;'>
        © 2025 Bring Engineering. All rights reserved.
    </p>
</div>
""", unsafe_allow_html=True)
