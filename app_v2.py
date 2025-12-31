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


# 페이지 설정
st.set_page_config(
    page_title="Bring Engineering TRL OS v2.0",
    page_icon="🚀",
    layout="wide",
    initial_sidebar_state="expanded"
)

# 세션 상태 초기화
if 'trl_engine' not in st.session_state:
    st.session_state.trl_engine = TRLEngine()
    st.session_state.project_manager = ProjectManager(st.session_state.trl_engine)
    st.session_state.document_generator = DocumentGenerator(st.session_state.trl_engine)

# 사이드바
with st.sidebar:
    st.title("🚀 TRL OS v2.0")
    st.markdown("---")
    
    # 프로젝트 선택/생성
    st.subheader("프로젝트 관리")
    
    # 프로젝트 목록
    projects = st.session_state.project_manager.list_projects()
    project_names = [p['name'] for p in projects] if projects else []
    
    if project_names:
        selected_project = st.selectbox("프로젝트 선택", project_names, key="selected_project")
        project_info = st.session_state.project_manager.get_project(selected_project)
        current_trl = project_info['current_trl'] if project_info else 1.0
    else:
        selected_project = None
        current_trl = 1.0
    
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
    
    st.markdown("---")
    
    # 메뉴
    if selected_project:
        menu = st.radio(
            "메뉴 선택",
            [
                "📊 대시보드",
                "📁 파일 관리",
                "📤 파일 업로드",
                "📥 파일 다운로드",
                "📝 문서 생성",
                "✅ 체크리스트",
                "👥 역할별 작업",
                "🏛️ 정부지원사업",
                "⚙️ TRL 규칙 보기"
            ],
            key="menu"
        )
    else:
        menu = "프로젝트를 선택하세요"
        st.info("먼저 프로젝트를 선택하거나 생성하세요")

# 메인 콘텐츠
st.title("Bring Engineering TRL OS v2.0")
st.markdown("> 유기적 파일 관리 및 협업 운영체계")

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
    
    if menu == "📊 대시보드":
        st.header(f"📊 {selected_project} 대시보드")
        
        if trl_info:
            col1, col2, col3 = st.columns(3)
            
            with col1:
                st.metric("현재 TRL", f"{current_trl}")
            with col2:
                next_target = st.session_state.trl_engine.get_next_target(current_trl)
                if next_target:
                    st.metric("다음 목표", f"TRL {next_target}")
                else:
                    st.metric("다음 목표", "최종 단계")
            with col3:
                st.metric("TRL 단계", trl_info.get('name', ''))
            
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
            if st.button("🔧 부족한 파일 자동 생성", type="primary"):
                created = file_manager.check_missing_files(current_trl)
                if created:
                    st.success(f"✅ {len(created)}개 파일이 자동 생성되었습니다!")
                    for file_info in created:
                        st.write(f"  - {file_info['name']}")
                else:
                    st.info("모든 필수 파일이 이미 존재합니다.")
    
    elif menu == "📁 파일 관리":
        st.header("📁 파일 관리")
        
        # 폴더 구조 보기
        st.subheader("폴더 구조")
        manual = file_manager.get_folder_manual()
        
        with st.expander("📂 전체 폴더 구조 보기"):
            st.json(manual)
        
        # 파일 목록
        st.subheader("파일 목록")
        
        folder_options = [
            "",
            "01_TRL_관리",
            "02_정부지원사업",
            "03_소프트웨어_개발",
            "04_하드웨어_개발",
            "05_토목_지식",
            "06_협업_자료",
            "07_역할별_작업"
        ]
        
        selected_folder = st.selectbox("폴더 선택", folder_options, key="file_list_folder")
        show_trl_files = st.checkbox("TRL별 파일 보기", key="show_trl_files")
        
        trl_for_files = None
        if show_trl_files:
            trl_for_files = st.number_input("TRL", min_value=1.0, max_value=3.0, value=current_trl, step=0.5, key="file_list_trl")
        
        if st.button("파일 목록 조회"):
            files = file_manager.list_files(selected_folder, trl_for_files)
            
            if files:
                st.write(f"**총 {len(files)}개 파일**")
                for file_info in files:
                    with st.expander(f"📄 {file_info['name']}"):
                        st.write(f"**경로**: {file_info['folder']}")
                        st.write(f"**크기**: {file_info['size']:,} bytes")
                        st.write(f"**수정일**: {file_info['modified']}")
            else:
                st.info("파일이 없습니다.")
    
    elif menu == "📤 파일 업로드":
        st.header("📤 파일 업로드")
        
        uploaded_file = st.file_uploader("파일 선택", type=None, key="upload_file")
        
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
        st.header("📥 파일 다운로드")
        
        # 파일 경로 입력
        file_path = st.text_input("파일 경로 (상대 경로)", key="download_path")
        
        if st.button("📥 다운로드", type="primary"):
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
        st.header("📝 문서 자동 생성")
        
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
        st.header("✅ TRL 체크리스트")
        
        checklist = checklist_manager.get_checklist(current_trl)
        progress = checklist_manager.get_progress(current_trl)
        
        # 진척도 표시
        col1, col2 = st.columns(2)
        with col1:
            st.metric("전체 진척도", f"{progress['progress_percent']}%")
            st.progress(progress['progress_percent'] / 100)
        with col2:
            st.metric("필수 항목 진척도", f"{progress['required_progress_percent']}%")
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
        st.header(f"👥 {user_role} 작업")
        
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
        st.header("🏛️ 정부지원사업 파일 관리")
        
        st.info("정부지원사업 관련 파일을 체계적으로 관리합니다.")
        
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
        st.header("⚙️ TRL 규칙 전체 보기")
        
        selected_trl = st.selectbox(
            "TRL 선택",
            [1.0, 1.5, 2.0, 2.5, 3.0],
            index=int(current_trl * 2 - 2) if current_trl <= 3.0 else 0,
            key="view_trl"
        )
        
        trl_info = st.session_state.trl_engine.get_trl_info(selected_trl)
        
        if trl_info:
            st.subheader(f"TRL {selected_trl}: {trl_info.get('name', '')}")
            st.info(trl_info.get('description', ''))
            
            col1, col2 = st.columns(2)
            
            with col1:
                st.write("**허용 활동**")
                for activity in trl_info.get('allowed_activities', []):
                    st.write(f"✅ {activity}")
            
            with col2:
                st.write("**금지 활동**")
                for activity in trl_info.get('prohibited_activities', []):
                    st.write(f"❌ {activity}")
            
            st.write("**필수 파일**")
            for file_name in trl_info.get('required_files', []):
                st.write(f"📄 {file_name}")

# 푸터
st.markdown("---")
st.caption("Bring Engineering TRL OS v2.0 | 유기적 파일 관리 및 협업 시스템")

