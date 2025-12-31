"""
TRL 단계별 가이드 뷰어
시각적 타임라인 및 상세 정보 표시
"""

import streamlit as st
from typing import Dict, Optional
from pathlib import Path
from core.trl_engine import TRLEngine
from core.trl1_content_manager import TRL1ContentManager


def render_trl_guide(trl_engine: TRLEngine, current_trl: float = 1.0, project_name: str = "새프로젝트"):
    """TRL 단계별 가이드 렌더링"""
    
    # 브랜드 색상 (#0058A9 - 진한 파란색)
    brand_blue = "#0058A9"
    
    # TRL 단계 목록 (1.0 ~ 3.0)
    trl_levels = [1.0, 1.5, 2.0, 2.5, 3.0]
    
    # 선택된 TRL 초기화
    if 'selected_trl_guide' not in st.session_state:
        st.session_state.selected_trl_guide = current_trl
    
    # 타임라인을 가장 상단에 렌더링 (헤더 바로 아래, 홈페이지 스타일)
    st.markdown(f"""
    <div style='background: {brand_blue}; padding: 1.5rem; border-radius: 10px; margin: -1rem -1rem 2rem -1rem; box-shadow: 0 2px 8px rgba(0,0,0,0.15);'>
        <h2 style='color: white; margin: 0 0 15px 0; font-size: 1.5rem; font-weight: 700;'>📍 TRL 단계 타임라인 (클릭하여 선택)</h2>
    </div>
    """, unsafe_allow_html=True)
    
    # 타임라인 렌더링
    render_trl_timeline(trl_levels, current_trl, trl_engine, "selected_trl_guide")
    
    st.markdown("---")
    
    # 선택된 TRL 상세 정보 표시
    selected_trl = st.session_state.get('selected_trl_guide', current_trl)
    trl_info = trl_engine.get_trl_info(selected_trl)
    
    # TRL 상세 정보 표시 (동그라미와 정보 박스)
    if trl_info:
        # TRL 정보 상단 박스 표시 (TRL 1.0 포함)
        render_trl_header_box(selected_trl, trl_info)
        
        # TRL 1.0인 경우 상세 카테고리 표시
        if abs(selected_trl - 1.0) < 0.01:
            st.markdown("---")
            render_trl1_detailed_categories(project_name)
        else:
            # 다른 TRL인 경우 상세 정보 표시
            render_trl_detail_content(selected_trl, trl_info, trl_engine, project_name)
    else:
        st.warning(f"TRL {selected_trl}에 대한 기본 정보를 찾을 수 없습니다.")


def render_trl_header_box(trl: float, trl_info: Dict):
    """TRL 상단 정보 박스 (동그라미 포함) - 순수 파란색 브랜드 색상"""
    one_line = trl_info.get('one_line', trl_info.get('name', ''))
    key_question = trl_info.get('key_question', '')
    description = trl_info.get('description', '')
    
    # 브랜드 색상 (#0058A9 - 진한 파란색)
    brand_blue = "#0058A9"
    brand_blue_dark = "#003D7A"
    
    st.markdown(f"""
    <div style='background: {brand_blue}; padding: 2rem; border-radius: 15px; margin-bottom: 2rem; box-shadow: 0 4px 8px rgba(0,0,0,0.15);'>
        <div style='display: flex; align-items: center; gap: 30px;'>
            <div style='flex-shrink: 0;'>
                <div style='position: relative; display: inline-block;'>
                    <svg width='120' height='120' style='transform: rotate(-90deg);'>
                        <circle cx='60' cy='60' r='50' fill='none' stroke='rgba(255,255,255,0.3)' stroke-width='8'/>
                        <circle cx='60' cy='60' r='50' fill='none' stroke='white' stroke-width='8' 
                                stroke-dasharray='{2 * 3.14159 * 50 * min((trl / 3.0 * 100), 100) / 100} {2 * 3.14159 * 50}' 
                                stroke-linecap='round'/>
                    </svg>
                    <div style='position: absolute; top: 50%; left: 50%; transform: translate(-50%, -50%); text-align: center;'>
                        <div style='font-size: 2rem; font-weight: 700; color: white;'>{trl}</div>
                        <div style='color: rgba(255,255,255,0.9); font-size: 0.9rem;'>TRL</div>
                    </div>
                </div>
            </div>
            <div style='flex: 1; color: white;'>
                <h2 style='color: white; margin: 0 0 10px 0; font-size: 1.8rem; font-weight: 700;'>{one_line}</h2>
                <p style='color: rgba(255,255,255,0.95); margin: 8px 0; font-size: 1.1rem; font-weight: 600; font-style: italic; border-left: 3px solid rgba(255,255,255,0.5); padding-left: 15px;'>{key_question}</p>
                <p style='color: rgba(255,255,255,0.85); margin: 15px 0 0 0; font-size: 0.95rem; line-height: 1.7;'>{description}</p>
            </div>
        </div>
    </div>
    """, unsafe_allow_html=True)


def render_trl1_detailed_categories(project_name: str):
    """TRL 1.0 상세 카테고리 표시 (25개 큰 틀)"""
    
    content_manager = TRL1ContentManager()
    categories = content_manager.get_all_categories()
    
    # 디버깅: 카테고리가 없으면 경고 표시
    if not categories:
        st.error("⚠️ 카테고리를 불러올 수 없습니다. YAML 파일을 확인하세요.")
        st.info(f"파일 경로: {content_manager.content_file}")
        st.info(f"파일 존재 여부: {content_manager.content_file.exists()}")
        
        with st.expander("디버깅 정보"):
            st.write("**Content 키:**")
            st.json(list(content_manager.content.keys()) if content_manager.content else [])
            if content_manager.content:
                trl1_data = content_manager.content.get('trl_1', {})
                st.write("**trl_1 키:**")
                st.json(list(trl1_data.keys()) if trl1_data else [])
                if trl1_data:
                    categories_data = trl1_data.get('categories', {})
                    st.write("**categories 개수:**")
                    st.write(len(categories_data) if categories_data else 0)
        return
    
    # 선택된 카테고리 확인
    selected_category_key = st.session_state.get('selected_category_key', None)
    
    # 카테고리가 선택되었으면 상세 화면 표시
    if selected_category_key:
        selected_category = None
        for cat in categories:
            if cat['key'] == selected_category_key:
                selected_category = cat
                break
        
        if selected_category:
            render_category_detail_view(selected_category, content_manager, project_name)
            return
    
    # 목록 화면 표시 (진한 파란색 브랜드 색상)
    brand_blue = "#0058A9"
    st.markdown(f"""
    <div style='background: {brand_blue}; padding: 1.5rem; border-radius: 10px; margin-bottom: 2rem; box-shadow: 0 4px 8px rgba(0,0,0,0.15);'>
        <h2 style='color: white; margin: 0; font-size: 1.8rem; font-weight: 700;'>📚 TRL 1: 기초 연구 단계 - 25개 큰 틀</h2>
        <p style='color: rgba(255,255,255,0.95); margin: 10px 0 0 0; font-size: 1rem;'>각 항목을 클릭하여 상세 내용을 확인하세요</p>
    </div>
    """, unsafe_allow_html=True)
    
    # 5열 그리드로 표시
    cols_per_row = 5
    for i in range(0, len(categories), cols_per_row):
        cols = st.columns(cols_per_row)
        for j, col in enumerate(cols):
            if i + j < len(categories):
                category = categories[i + j]
                with col:
                    # 카테고리 카드
                    st.markdown(f"""
                    <div style='background: white; padding: 15px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); margin-bottom: 15px; cursor: pointer; border: 2px solid #E0E0E0; transition: all 0.3s;'>
                        <div style='font-weight: 700; font-size: 1.1rem; color: #0058A9; margin-bottom: 8px;'>{i+j+1}. {category['title'][:20]}...</div>
                        <div style='font-size: 0.85rem; color: #666; margin-bottom: 5px;'>{category['items_count']}개 항목</div>
                        <div style='font-size: 0.75rem; color: #999;'>{category['duration']}</div>
                    </div>
                    """, unsafe_allow_html=True)
                    
                    # 클릭 버튼 - 클릭하면 세션 상태 업데이트
                    if st.button(f"📄 열기", key=f"open_category_{category['key']}", use_container_width=True):
                        st.session_state.selected_category_key = category['key']
                        st.rerun()


def render_category_detail_view(category: Dict, content_manager: TRL1ContentManager, project_name: str):
    """카테고리 상세 화면 전체 화면 표시"""
    
    # 뒤로 가기 버튼
    col1, col2 = st.columns([1, 10])
    with col1:
        if st.button("⬅️ 뒤로", key="back_to_list", use_container_width=True):
            if 'selected_category_key' in st.session_state:
                del st.session_state.selected_category_key
            st.rerun()
    
    # 제목 헤더
    st.markdown(f"""
    <div style='background: linear-gradient(135deg, #1e3c72 0%, #2a5298 100%); padding: 2rem; border-radius: 15px; margin-bottom: 2rem;'>
        <h1 style='color: white; margin: 0; font-size: 2.5rem;'>{category['title']}</h1>
        <p style='color: rgba(255,255,255,0.9); margin: 10px 0 0 0; font-size: 1.1rem;'>{category['description']}</p>
    </div>
    """, unsafe_allow_html=True)
    
    # 기본 정보
    col1, col2, col3 = st.columns(3)
    with col1:
        st.metric("항목 수", f"{category['items_count']}개")
    with col2:
        st.metric("기간", category['duration'])
    with col3:
        st.metric("담당", category['responsible'])
    
    st.markdown("---")
    
    # 파일 생성/로드
    try:
        file_path = content_manager.ensure_detail_file(category['key'], project_name)
        
        # 파일 내용 표시
        if file_path.exists():
            with open(file_path, 'r', encoding='utf-8') as f:
                file_content = f.read()
            
            # 파일 내용 전체 화면으로 표시
            st.markdown("### 📄 상세 내용")
            st.markdown(file_content)
            
            # 다운로드 버튼
            st.download_button(
                "💾 파일 다운로드",
                file_content,
                file_name=file_path.name,
                mime="text/markdown",
                key=f"download_{category['key']}"
            )
        else:
            st.warning("파일이 아직 생성되지 않았습니다.")
            
    except Exception as e:
        st.error(f"오류: {str(e)}")
    
    # 상세 정보
    detail = content_manager.get_category_detail(category['key'])
    if detail:
        st.markdown("---")
        st.markdown("### 📋 주요 항목")
        
        if 'key_items' in detail and detail['key_items']:
            for idx, item in enumerate(detail['key_items'], 1):
                st.markdown(f"- **{idx}.** {item}")
        
        if 'data_collection' in detail and detail['data_collection']:
            st.markdown("---")
            st.markdown("### 📊 수집 데이터")
            for key, value in detail['data_collection'].items():
                st.markdown(f"- **{key}**: {value}")



def render_trl_timeline(trl_levels: list, current_trl: float, trl_engine: TRLEngine, selected_trl_key: str = "timeline_trl"):
    """TRL 타임라인 렌더링 (클릭 가능)"""
    
    selected_trl = st.session_state.get(selected_trl_key, current_trl)
    
    # 타임라인 컨테이너
    st.markdown("""
    <div style='display: flex; justify-content: space-between; align-items: center; margin: 20px 0; position: relative;'>
        <div style='position: absolute; top: 50%; left: 0; right: 0; height: 3px; background: linear-gradient(to right, #4CAF50, #81C784, #FFC107, #FF9800, #F44336); z-index: 0; border-radius: 2px;'></div>
    </div>
    """, unsafe_allow_html=True)
    
    # Streamlit 버튼으로 각 TRL 박스 생성
    cols = st.columns(len(trl_levels))
    
    for idx, (col, trl) in enumerate(zip(cols, trl_levels)):
        with col:
            trl_info = trl_engine.get_trl_info(trl)
            is_current = trl == current_trl
            is_passed = trl < current_trl
            is_selected = trl == selected_trl
            
            # 박스 색상 결정 (순수 파란색 브랜드 색상)
            brand_blue = "#0058A9"  # 진한 파란색
            if is_selected:
                box_bg = brand_blue
                box_border = brand_blue
                text_color = "white"
                shadow = "0 6px 12px rgba(30, 136, 229, 0.4)"
            elif is_current:
                box_bg = brand_blue
                box_border = brand_blue
                text_color = "white"
                shadow = "0 4px 8px rgba(30, 136, 229, 0.3)"
            elif is_passed:
                box_bg = "#90CAF9"  # 연한 파란색
                box_border = brand_blue
                text_color = "white"
                shadow = "0 2px 4px rgba(30, 136, 229, 0.2)"
            else:
                box_bg = "#FFFFFF"
                box_border = "#E0E0E0"
                text_color = "#666"
                shadow = "0 2px 4px rgba(0,0,0,0.1)"
            
            # 한 줄 정의와 핵심 질문 가져오기
            one_line = trl_info.get('one_line', trl_info.get('name', '')) if trl_info else ''
            key_question = trl_info.get('key_question', '') if trl_info else ''
            
            # 동그라미 버튼 (카드 형태로 개선)
            card_html = f"""
            <div style='
                background: {box_bg}; 
                border: 3px solid {box_border}; 
                border-radius: 15px; 
                padding: 20px 15px; 
                text-align: center; 
                cursor: pointer;
                transition: all 0.3s ease;
                box-shadow: {shadow};
                min-height: 140px;
                display: flex;
                flex-direction: column;
                justify-content: center;
                position: relative;
                z-index: 1;
            ' 
            onmouseover="this.style.transform='translateY(-5px)'; this.style.boxShadow='0 8px 16px rgba(0,0,0,0.2)';"
            onmouseout="this.style.transform='translateY(0)'; this.style.boxShadow='{shadow}';">
                <div style='font-weight: 700; font-size: 1.3rem; color: {text_color}; margin-bottom: 8px;'>TRL {trl}</div>
                <div style='font-size: 0.95rem; font-weight: 600; color: {text_color}; opacity: 0.95; margin-bottom: 6px; line-height: 1.3;'>{one_line}</div>
                <div style='font-size: 0.8rem; color: {text_color}; opacity: 0.85; font-style: italic; border-top: 1px solid rgba(255,255,255,0.3); padding-top: 8px; margin-top: 8px;'>{key_question}</div>
            </div>
            """
            
            st.markdown(card_html, unsafe_allow_html=True)
            
            # 클릭 이벤트를 위한 버튼 (투명하게)
            if st.button("", key=f"trl_btn_{trl}", use_container_width=True):
                st.session_state[selected_trl_key] = trl
                st.rerun()


def render_trl_detail_content(trl: float, trl_info: Dict, trl_engine: TRLEngine, project_name: str = "새프로젝트"):
    """TRL 상세 내용 렌더링 (헤더 박스 제외)"""
    
    col1, col2, col3 = st.columns(3)
    
    # 왼쪽: 필수 활동
    with col1:
        st.markdown("""
        <div style='background: white; padding: 25px; border-radius: 15px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); min-height: 500px;'>
            <h3 style='color: #0058A9; margin: 0 0 20px 0; font-size: 1.3rem; border-bottom: 2px solid #0058A9; padding-bottom: 10px;'>✓ 필수 활동</h3>
        </div>
        """, unsafe_allow_html=True)
        
        allowed_activities = trl_info.get('allowed_activities', [])
        if allowed_activities:
            st.markdown("#### ✅ 허용 활동")
            for idx, activity in enumerate(allowed_activities, 1):
                st.markdown(f"""
                <div style='background: #E3F2FD; padding: 15px; border-radius: 8px; margin-bottom: 10px; border-left: 4px solid #0058A9;'>
                    <div style='display: flex; align-items: center; gap: 10px;'>
                        <span style='color: #0058A9; font-size: 1.2rem; font-weight: 700;'>{idx}.</span>
                        <span style='font-weight: 500; color: #333; font-size: 1rem;'>{activity}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("허용 활동이 정의되지 않았습니다.")
        
        # 금지 활동도 표시
        prohibited_activities = trl_info.get('prohibited_activities', [])
        if prohibited_activities:
            st.markdown("---")
            st.markdown("""
            <div style='margin-top: 20px;'>
                <h4 style='color: #F44336; margin: 0 0 15px 0; font-size: 1.1rem;'>❌ 금지 활동</h4>
            </div>
            """, unsafe_allow_html=True)
            for idx, activity in enumerate(prohibited_activities, 1):
                st.markdown(f"""
                <div style='background: #FFEBEE; padding: 15px; border-radius: 8px; margin-bottom: 10px; border-left: 4px solid #F44336;'>
                    <div style='display: flex; align-items: center; gap: 10px;'>
                        <span style='color: #F44336; font-size: 1.2rem; font-weight: 700;'>{idx}.</span>
                        <span style='font-weight: 500; color: #333; font-size: 1rem;'>{activity}</span>
                    </div>
                </div>
                """, unsafe_allow_html=True)
    
    # 가운데: 산출물 (보고서 및 문서)
    with col2:
        st.markdown("""
        <div style='background: white; padding: 25px; border-radius: 15px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); min-height: 500px;'>
            <h3 style='color: #4CAF50; margin: 0 0 20px 0; font-size: 1.3rem; border-bottom: 2px solid #4CAF50; padding-bottom: 10px;'>📄 산출물 (보고서 및 문서)</h3>
        </div>
        """, unsafe_allow_html=True)
        
        required_files = trl_info.get('required_files', [])
        if required_files:
            st.markdown("#### 필수 산출물")
            for idx, file_name in enumerate(required_files, 1):
                # 파일 타입별 아이콘
                if '.md' in file_name or '보고서' in file_name:
                    file_icon = "📋"
                elif '계획서' in file_name:
                    file_icon = "📝"
                elif '분석' in file_name or '조사' in file_name:
                    file_icon = "📊"
                else:
                    file_icon = "📄"
                
                st.markdown(f"""
                <div style='background: #E8F5E9; padding: 15px; border-radius: 8px; margin-bottom: 10px; border-left: 4px solid #4CAF50;'>
                    <div style='display: flex; align-items: center; gap: 10px;'>
                        <span style='color: #4CAF50; font-size: 1.5rem;'>{file_icon}</span>
                        <div style='flex: 1;'>
                            <div style='font-weight: 600; color: #333; font-size: 1rem; margin-bottom: 5px;'>{idx}. {file_name}</div>
                            <div style='font-size: 0.85rem; color: #666;'>필수 문서</div>
                        </div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
        else:
            st.info("필수 산출물이 정의되지 않았습니다.")
        
        # 다음 단계 정보
        next_target = trl_info.get('next_target')
        if next_target:
            st.markdown("---")
            st.markdown(f"""
            <div style='background: #FFF3E0; padding: 20px; border-radius: 8px; margin-top: 20px; border-left: 4px solid #FF9800;'>
                <div style='font-weight: 600; color: #333; margin-bottom: 10px; font-size: 1.1rem;'>🎯 다음 목표</div>
                <div style='font-size: 1.5rem; font-weight: 700; color: #FF9800; margin-bottom: 5px;'>TRL {next_target}</div>
                <div style='font-size: 0.9rem; color: #666;'>다음 단계로 진행하려면 모든 필수 활동과 산출물을 완료하세요</div>
            </div>
            """, unsafe_allow_html=True)
    
    # 오른쪽: TRL 상세 설명 및 문서
    with col3:
        st.markdown(f"""
        <div style='background: white; padding: 25px; border-radius: 15px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); height: 100%;'>
            <h3 style='color: #9C27B0; margin: 0 0 20px 0; font-size: 1.3rem; border-bottom: 2px solid #9C27B0; padding-bottom: 10px;'>✓ TRL {trl}: {trl_info.get('name', '')}</h3>
        </div>
        """, unsafe_allow_html=True)
        
        # TRL 설명
        description = trl_info.get('description', '')
        st.markdown(f"""
        <div style='background: #F3E5F5; padding: 15px; border-radius: 8px; margin-bottom: 20px; border-left: 4px solid #9C27B0;'>
            <div style='color: #333; line-height: 1.6;'>{description}</div>
        </div>
        """, unsafe_allow_html=True)
        
        # 핵심 문서
        st.markdown("""
        <div style='margin-top: 20px;'>
            <h4 style='color: #9C27B0; margin: 0 0 15px 0;'>📚 핵심 문서</h4>
        </div>
        """, unsafe_allow_html=True)
        
        required_files = trl_info.get('required_files', [])
        for file_name in required_files:
            st.markdown(f"""
            <div style='background: #F3E5F5; padding: 12px; border-radius: 8px; margin-bottom: 10px; border-left: 4px solid #9C27B0;'>
                <div style='display: flex; align-items: center; gap: 10px;'>
                    <span style='color: #9C27B0; font-size: 1.2rem;'>📄</span>
                    <span style='font-weight: 500; color: #333;'>{file_name}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        # 다음 단계로 진행 버튼
        next_target = trl_info.get('next_target')
        if next_target:
            st.markdown("---")
            if st.button("🚀 다음 단계로 진행", type="primary", use_container_width=True):
                st.success(f"TRL {next_target}로 진행합니다!")
                st.info("대표 권한으로 TRL을 변경할 수 있습니다.")
    
    # 추가 정보 섹션
    st.markdown("---")
    
    col_info1, col_info2 = st.columns(2)
    
    with col_info1:
        st.markdown("### 📋 활동 체크리스트")
        allowed_activities = trl_info.get('allowed_activities', [])
        for idx, activity in enumerate(allowed_activities, 1):
            checked = st.checkbox(f"{idx}. {activity}", key=f"activity_check_{trl}_{idx}")
    
    with col_info2:
        st.markdown("### 📄 문서 생성 상태")
        required_files = trl_info.get('required_files', [])
        for idx, file_name in enumerate(required_files, 1):
            file_exists = st.checkbox(f"{idx}. {file_name}", key=f"file_check_{trl}_{idx}")
            if not file_exists:
                if st.button(f"생성", key=f"create_file_{trl}_{idx}"):
                    st.info(f"{file_name} 파일을 생성합니다.")

