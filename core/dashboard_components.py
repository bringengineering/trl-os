"""
대시보드 컴포넌트
역할별 대시보드, 차트, 시각화 등
"""

import streamlit as st
from typing import Dict, List, Optional
from datetime import datetime, timedelta
import json
from pathlib import Path


def render_role_dashboard(role: str, current_trl: float, project_name: str, trl_engine, file_manager, checklist_manager):
    """역할별 대시보드 렌더링"""
    
    if role == "선임연구원":
        render_researcher_dashboard(current_trl, project_name, trl_engine, file_manager, checklist_manager)
    elif role == "개발자":
        render_developer_dashboard(current_trl, project_name, trl_engine, file_manager)
    elif role == "기획자":
        render_planner_dashboard(current_trl, project_name, trl_engine, file_manager)
    elif role == "대표":
        render_ceo_dashboard(current_trl, project_name, trl_engine, file_manager)


def render_researcher_dashboard(trl: float, project_name: str, trl_engine, file_manager, checklist_manager):
    """연구원 대시보드"""
    st.markdown("""
    <div style='background: #0058A9; padding: 2rem; border-radius: 15px; margin-bottom: 2rem; box-shadow: 0 4px 8px rgba(0,0,0,0.15);'>
        <h1 style='color: white; margin: 0; font-size: 2.5rem;'>📊 연구원 대시보드</h1>
        <p style='color: rgba(255,255,255,0.9); margin: 10px 0 0 0; font-size: 1.1rem;'>보고서 작성 및 연구 관리</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # 보고서 작성 도구
        st.markdown("### 📝 보고서 작성 도구")
        report_content = st.text_area(
            "보고서 내용",
            height=300,
            placeholder="보고서 내용을 작성하세요...",
            key="report_content"
        )
        
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            if st.button("💾 문서 저장", type="primary", use_container_width=True):
                st.success("문서가 저장되었습니다!")
        with col_btn2:
            if st.button("📤 문서 제출", use_container_width=True):
                st.success("문서가 제출되었습니다!")
        
        st.markdown("---")
        
        # 연구 체크리스트
        st.markdown("### ✅ 연구 체크리스트")
        checklist = checklist_manager.get_checklist(trl)
        progress = checklist_manager.get_progress(trl)
        
        for item in checklist[:5]:  # 최대 5개만 표시
            col_check, col_prog = st.columns([1, 4])
            with col_check:
                checked = st.checkbox("", value=item['completed'], key=f"res_check_{item['id']}")
                if checked != item['completed']:
                    checklist_manager.update_item(trl, item['id'], checked)
                    st.rerun()
            with col_prog:
                status = "완료" if item['completed'] else "진행중"
                status_color = "#4CAF50" if item['completed'] else "#FF9800"
                progress_val = 100 if item['completed'] else 50
                
                st.markdown(f"""
                <div style='background: white; padding: 10px; border-radius: 5px; border-left: 4px solid {status_color};'>
                    <div style='display: flex; justify-content: space-between; align-items: center;'>
                        <span style='font-weight: 600;'>{item['item']}</span>
                        <span style='color: {status_color}; font-size: 0.9rem;'>{status}</span>
                    </div>
                    <div style='background: #f0f0f0; height: 6px; border-radius: 3px; margin-top: 5px;'>
                        <div style='background: {status_color}; height: 6px; width: {progress_val}%; border-radius: 3px;'></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
    
    with col2:
        # 동원 검토
        st.markdown("### 📚 동원 검토")
        search_query = st.text_input("검색", placeholder="문서 검색...", key="researcher_search")
        
        # 문서 목록 (예시)
        documents = [
            {"name": "최신 AI 논문 2024", "size": "최신", "type": "PDF"},
            {"name": "재난 대응 트렌드", "size": "6B", "type": "PDF"},
            {"name": "토목 기술 자료", "size": "9S", "type": "PDF"},
        ]
        
        for doc in documents:
            st.markdown(f"""
            <div style='background: white; padding: 15px; border-radius: 8px; margin-bottom: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'>
                <div style='display: flex; align-items: center; gap: 10px;'>
                    <div style='width: 40px; height: 40px; background: #f0f0f0; border-radius: 5px; display: flex; align-items: center; justify-content: center;'>
                        📄
                    </div>
                    <div style='flex: 1;'>
                        <div style='font-weight: 600;'>{doc['name']}</div>
                        <div style='font-size: 0.8rem; color: #666;'>{doc['size']} • {doc['type']}</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        if st.button("📤 검토 제출", use_container_width=True):
            st.success("검토가 제출되었습니다!")


def render_developer_dashboard(trl: float, project_name: str, trl_engine, file_manager):
    """개발자 대시보드"""
    st.markdown("""
    <div style='background: linear-gradient(135deg, #f093fb 0%, #f5576c 100%); padding: 2rem; border-radius: 15px; margin-bottom: 2rem;'>
        <h1 style='color: white; margin: 0; font-size: 2.5rem;'>💻 개발자 대시보드</h1>
        <p style='color: rgba(255,255,255,0.9); margin: 10px 0 0 0; font-size: 1.1rem;'>개발 과제 및 코드 관리</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns([2, 1])
    
    with col1:
        # 개발 과제 (칸반 보드)
        st.markdown("### 📋 개발 과제")
        
        kanban_col1, kanban_col2, kanban_col3 = st.columns(3)
        
        with kanban_col1:
            st.markdown("#### 할 일")
            tasks_todo = [
                {"id": "#123", "title": "새로운 기능 구현", "assignee": "👤"},
                {"id": "#124", "title": "새로운 기능 구현", "assignee": "👤"},
            ]
            for task in tasks_todo:
                st.markdown(f"""
                <div style='background: white; padding: 15px; border-radius: 8px; margin-bottom: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'>
                    <div style='font-weight: 600; margin-bottom: 5px;'>{task['title']} {task['id']}</div>
                    <div style='text-align: right;'>{task['assignee']}</div>
                </div>
                """, unsafe_allow_html=True)
        
        with kanban_col2:
            st.markdown("#### 진행중")
            tasks_progress = [
                {"id": "#456", "title": "ML 수정", "assignees": "👤👤"},
            ]
            for task in tasks_progress:
                st.markdown(f"""
                <div style='background: white; padding: 15px; border-radius: 8px; margin-bottom: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); border-left: 4px solid #FF9800;'>
                    <div style='font-weight: 600; margin-bottom: 5px;'>{task['title']} {task['id']}</div>
                    <div style='text-align: right;'>{task['assignees']}</div>
                </div>
                """, unsafe_allow_html=True)
        
        with kanban_col3:
            st.markdown("#### 완료")
            tasks_done = [
                {"id": "#121", "title": "새로운 기능 구현", "assignee": "👤"},
                {"id": "#123", "title": "새로운 기능 구현", "assignee": "👤"},
            ]
            for task in tasks_done:
                st.markdown(f"""
                <div style='background: white; padding: 15px; border-radius: 8px; margin-bottom: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); border-left: 4px solid #4CAF50;'>
                    <div style='font-weight: 600; margin-bottom: 5px;'>{task['title']} {task['id']}</div>
                    <div style='text-align: right;'>{task['assignee']}</div>
                </div>
                """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # 코드 리뷰 체크리스트
        st.markdown("### 🔍 코드 리뷰 체크리스트")
        commits = [
            {"id": "#789", "status": "승인", "status_color": "#4CAF50"},
            {"id": "#790", "status": "대기", "status_color": "#FF9800"},
            {"id": "#791", "status": "승인", "status_color": "#4CAF50"},
        ]
        
        for commit in commits:
            st.markdown(f"""
            <div style='background: white; padding: 15px; border-radius: 8px; margin-bottom: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'>
                <div style='display: flex; justify-content: space-between; align-items: center;'>
                    <span style='font-weight: 600;'>커밋 {commit['id']}</span>
                    <span style='color: {commit['status_color']}; font-weight: 600;'>{commit['status']}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        col_btn1, col_btn2 = st.columns(2)
        with col_btn1:
            st.button("🔍 리뷰 시작", use_container_width=True)
        with col_btn2:
            st.button("💬 코멘트 추가", use_container_width=True)
    
    with col2:
        # 기술 사양
        st.markdown("### ⚙️ 기술 사양")
        st.markdown("""
        <div style='background: white; padding: 15px; border-radius: 8px; margin-bottom: 15px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'>
            <a href='#' style='color: #0058A9; text-decoration: none;'>📄 문서서식 확인</a>
        </div>
        <div style='background: white; padding: 15px; border-radius: 8px; margin-bottom: 15px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'>
            <a href='#' style='color: #0058A9; text-decoration: none;'>🔌 API 관리, 코드 확인</a>
        </div>
        """, unsafe_allow_html=True)
        
        st.button("📤 코드 푸시", use_container_width=True)
        st.button("🔨 빌드 실행", use_container_width=True)
        
        st.markdown("---")
        
        # API 담당
        st.markdown("### 🔌 API 담당")
        st.code("""
{
  "version": "1.5.0",
  "endpoint": "/api/v1/trl",
  "method": "POST"
}
        """, language="json")
        st.button("📋 복사", use_container_width=True)


def render_planner_dashboard(trl: float, project_name: str, trl_engine, file_manager):
    """기획자 대시보드"""
    st.markdown("""
    <div style='background: linear-gradient(135deg, #4facfe 0%, #00f2fe 100%); padding: 2rem; border-radius: 15px; margin-bottom: 2rem;'>
        <h1 style='color: white; margin: 0; font-size: 2.5rem;'>📅 기획자 대시보드</h1>
        <p style='color: rgba(255,255,255,0.9); margin: 10px 0 0 0; font-size: 1.1rem;'>프로젝트 계획 및 리소스 관리</p>
    </div>
    """, unsafe_allow_html=True)
    
    col1, col2 = st.columns(2)
    
    with col1:
        # 프로젝트 계획 (간트 차트 스타일)
        st.markdown("### 📊 프로젝트 계획")
        
        # 간단한 타임라인 표시
        phases = [
            {"name": "설계", "start": "2024-01", "end": "2024-03", "progress": 100},
            {"name": "개발", "start": "2024-03", "end": "2024-06", "progress": 60},
            {"name": "테스트", "start": "2024-06", "end": "2024-08", "progress": 0},
            {"name": "배포", "start": "2024-08", "end": "2024-09", "progress": 0},
        ]
        
        for phase in phases:
            st.markdown(f"""
            <div style='background: white; padding: 15px; border-radius: 8px; margin-bottom: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'>
                <div style='display: flex; justify-content: space-between; margin-bottom: 10px;'>
                    <span style='font-weight: 600;'>{phase['name']}</span>
                    <span style='color: #666; font-size: 0.9rem;'>{phase['start']} ~ {phase['end']}</span>
                </div>
                <div style='background: #f0f0f0; height: 8px; border-radius: 4px;'>
                    <div style='background: #4CAF50; height: 8px; width: {phase['progress']}%; border-radius: 4px;'></div>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        st.button("➕ 새 프로젝트 생성", use_container_width=True)
        
        st.markdown("---")
        
        # 리소스 할당
        st.markdown("### 👥 리소스 할당")
        resources = [
            {"name": "선임연구원", "allocation": "80%"},
            {"name": "개발자", "allocation": "60%"},
            {"name": "기획자", "allocation": "40%"},
        ]
        
        for resource in resources:
            st.markdown(f"""
            <div style='background: white; padding: 15px; border-radius: 8px; margin-bottom: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'>
                <div style='display: flex; justify-content: space-between;'>
                    <span style='font-weight: 600;'>{resource['name']}</span>
                    <span style='color: #0058A9; font-weight: 600;'>{resource['allocation']}</span>
                </div>
            </div>
            """, unsafe_allow_html=True)
        
        st.button("📊 리소스 할당", use_container_width=True)
    
    with col2:
        # 타임라인
        st.markdown("### 📅 타임라인")
        events = [
            {"date": "2024-01-15", "title": "기획 문서 업데이트"},
            {"date": "2024-02-20", "title": "이해관계자 미팅"},
            {"date": "2024-03-10", "title": "중간 검토"},
        ]
        
        for event in events:
            st.markdown(f"""
            <div style='background: white; padding: 15px; border-radius: 8px; margin-bottom: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); border-left: 4px solid #0058A9;'>
                <div style='color: #666; font-size: 0.9rem; margin-bottom: 5px;'>{event['date']}</div>
                <div style='font-weight: 600;'>{event['title']}</div>
            </div>
            """, unsafe_allow_html=True)
        
        st.button("➕ 새 이벤트 추가", use_container_width=True)
        
        st.markdown("---")
        
        # 이상 탐지
        st.markdown("### ⚠️ 이상 탐지")
        anomalies = [
            {"title": "기획 문서 업데이트 지연", "severity": "높음"},
            {"title": "리소스 할당 불균형", "severity": "중간"},
        ]
        
        for anomaly in anomalies:
            severity_color = "#F44336" if anomaly['severity'] == "높음" else "#FF9800"
            st.markdown(f"""
            <div style='background: white; padding: 15px; border-radius: 8px; margin-bottom: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); border-left: 4px solid {severity_color};'>
                <div style='font-weight: 600; margin-bottom: 5px;'>{anomaly['title']}</div>
                <div style='color: {severity_color}; font-size: 0.9rem;'>심각도: {anomaly['severity']}</div>
            </div>
            """, unsafe_allow_html=True)


def render_ceo_dashboard(trl: float, project_name: str, trl_engine, file_manager):
    """대표 대시보드"""
    st.markdown("""
    <div style='background: linear-gradient(135deg, #fa709a 0%, #fee140 100%); padding: 2rem; border-radius: 15px; margin-bottom: 2rem;'>
        <h1 style='color: white; margin: 0; font-size: 2.5rem;'>👔 대표 대시보드</h1>
        <p style='color: rgba(255,255,255,0.9); margin: 10px 0 0 0; font-size: 1.1rem;'>전체 프로젝트 총괄 및 승인 관리</p>
    </div>
    """, unsafe_allow_html=True)
    
    # 주요 KPI
    st.markdown("### 📊 주요 KPI")
    kpi_col1, kpi_col2, kpi_col3 = st.columns(3)
    
    with kpi_col1:
        st.markdown("""
        <div style='background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); text-align: center;'>
            <div style='color: #666; font-size: 0.9rem; margin-bottom: 10px;'>총 매출</div>
            <div style='font-size: 2rem; font-weight: 700; color: #0058A9;'>₩70,532M</div>
            <div style='color: #4CAF50; font-size: 0.9rem; margin-top: 5px;'>+73% 증가</div>
        </div>
        """, unsafe_allow_html=True)
    
    with kpi_col2:
        st.markdown("""
        <div style='background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); text-align: center;'>
            <div style='color: #666; font-size: 0.9rem; margin-bottom: 10px;'>프로젝트 완료율</div>
            <div style='font-size: 2rem; font-weight: 700; color: #0058A9;'>85%</div>
            <div style='color: #4CAF50; font-size: 0.9rem; margin-top: 5px;'>+18% 증가</div>
        </div>
        """, unsafe_allow_html=True)
    
    with kpi_col3:
        st.markdown("""
        <div style='background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); text-align: center;'>
            <div style='color: #666; font-size: 0.9rem; margin-bottom: 10px;'>고객 만족도</div>
            <div style='font-size: 2rem; font-weight: 700; color: #0058A9;'>92%</div>
            <div style='color: #4CAF50; font-size: 0.9rem; margin-top: 5px;'>+12% 증가</div>
        </div>
        """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    col1, col2 = st.columns(2)
    
    with col1:
        # 예산 개요
        st.markdown("### 💰 예산 개요")
        st.markdown("""
        <div style='background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'>
            <div style='display: flex; justify-content: space-between; margin-bottom: 15px;'>
                <span style='font-weight: 600;'>현재 예산</span>
                <span style='font-size: 1.5rem; font-weight: 700; color: #0058A9;'>₩3,332M</span>
            </div>
            <div style='display: flex; justify-content: space-between; margin-bottom: 15px;'>
                <span style='font-weight: 600;'>총 예산</span>
                <span style='font-size: 1.2rem; color: #666;'>₩13,390M</span>
            </div>
            <div style='background: #f0f0f0; height: 20px; border-radius: 10px; overflow: hidden;'>
                <div style='background: linear-gradient(90deg, #4CAF50 0%, #FF9800 50%, #F44336 100%); height: 20px; width: 25%; border-radius: 10px;'></div>
            </div>
            <div style='margin-top: 10px; color: #666; font-size: 0.9rem;'>예산 소진율: 25%</div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # 승인 대기열
        st.markdown("### ⏳ 승인 대기열")
        approvals = [
            {"id": "#101", "title": "예산 승인 요청", "time": "2시간 전"},
            {"id": "#202", "title": "인력 채용 요청", "time": "3시간 전"},
        ]
        
        for approval in approvals:
            st.markdown(f"""
            <div style='background: white; padding: 15px; border-radius: 8px; margin-bottom: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'>
                <div style='font-weight: 600; margin-bottom: 5px;'>{approval['title']} {approval['id']}</div>
                <div style='color: #666; font-size: 0.9rem; margin-bottom: 10px;'>{approval['time']}</div>
                <div style='display: flex; gap: 10px;'>
                    <button style='flex: 1; padding: 8px; background: #4CAF50; color: white; border: none; border-radius: 5px; cursor: pointer;'>승인</button>
                    <button style='flex: 1; padding: 8px; background: #F44336; color: white; border: none; border-radius: 5px; cursor: pointer;'>반려</button>
                </div>
            </div>
            """, unsafe_allow_html=True)
    
    with col2:
        # 임원 회의 일정
        st.markdown("### 📅 임원 회의 일정")
        meetings = [
            {"date": "2024-01-15", "time": "18:30", "attendees": "40명"},
            {"date": "2024-01-22", "time": "16:00", "attendees": "35명"},
        ]
        
        for meeting in meetings:
            st.markdown(f"""
            <div style='background: white; padding: 15px; border-radius: 8px; margin-bottom: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); border-left: 4px solid #0058A9;'>
                <div style='font-weight: 600; margin-bottom: 5px;'>{meeting['date']} {meeting['time']}</div>
                <div style='color: #666; font-size: 0.9rem;'>참석자: {meeting['attendees']}</div>
            </div>
            """, unsafe_allow_html=True)


def render_collaboration_dashboard(project_name: str, current_trl: float, checklist_manager, trl_engine):
    """협업 대시보드"""
    st.markdown("""
    <div style='background: #0058A9; padding: 2rem; border-radius: 15px; margin-bottom: 2rem; box-shadow: 0 4px 8px rgba(0,0,0,0.15);'>
        <h1 style='color: white; margin: 0; font-size: 2.5rem;'>🤝 협업 대시보드</h1>
        <p style='color: rgba(255,255,255,0.9); margin: 10px 0 0 0; font-size: 1.1rem;'>팀 협업 및 진행 상황</p>
    </div>
    """, unsafe_allow_html=True)
    
    # 체크리스트 및 진척도
    col1, col2, col3 = st.columns([2, 1, 1])
    
    with col1:
        st.markdown("### ✅ 체크리스트")
        checklist = checklist_manager.get_checklist(current_trl)
        progress = checklist_manager.get_progress(current_trl)
        
        # TRL별로 그룹화
        trl_sections = {}
        for item in checklist:
            trl = item.get('trl', current_trl)
            if trl not in trl_sections:
                trl_sections[trl] = []
            trl_sections[trl].append(item)
        
        for trl, items in trl_sections.items():
            with st.expander(f"TRL {trl}: {trl_engine.get_trl_info(trl).get('name', '')}", expanded=True):
                for item in items:
                    col_check, col_info = st.columns([1, 5])
                    with col_check:
                        checked = st.checkbox("", value=item['completed'], key=f"collab_{item['id']}")
                        if checked != item['completed']:
                            checklist_manager.update_item(trl, item['id'], checked)
                            st.rerun()
                    with col_info:
                        status = "완료" if item['completed'] else "진행중"
                        status_color = "#4CAF50" if item['completed'] else "#FF9800"
                        progress_val = 100 if item['completed'] else 50
                        
                        st.markdown(f"""
                        <div style='background: white; padding: 10px; border-radius: 5px; margin-bottom: 5px; border-left: 4px solid {status_color};'>
                            <div style='display: flex; justify-content: space-between; align-items: center; margin-bottom: 5px;'>
                                <span style='font-weight: 600;'>{item['item']}</span>
                                <span style='color: {status_color}; font-size: 0.9rem;'>{status}</span>
                            </div>
                            <div style='background: #f0f0f0; height: 6px; border-radius: 3px;'>
                                <div style='background: {status_color}; height: 6px; width: {progress_val}%; border-radius: 3px;'></div>
                            </div>
                        </div>
                        """, unsafe_allow_html=True)
    
    with col2:
        st.markdown("### 📊 진척도")
        overall_progress = progress['progress_percent']
        
        st.markdown(f"""
        <div style='background: white; padding: 20px; border-radius: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); text-align: center;'>
            <div style='font-size: 3rem; font-weight: 700; color: #0058A9; margin-bottom: 10px;'>{overall_progress}%</div>
            <div style='background: #f0f0f0; height: 20px; border-radius: 10px; overflow: hidden;'>
                <div style='background: #0058A9; height: 20px; width: {overall_progress}%; border-radius: 10px;'></div>
            </div>
        </div>
        """, unsafe_allow_html=True)
        
        st.markdown("---")
        
        # TRL별 진척도
        st.markdown("#### TRL별 진척도")
        for trl in [1.0, 1.5, 2.0, 2.5, 3.0]:
            if trl <= current_trl:
                trl_progress = 100 if trl < current_trl else 50
                trl_info = trl_engine.get_trl_info(trl)
                st.markdown(f"""
                <div style='margin-bottom: 10px;'>
                    <div style='display: flex; justify-content: space-between; margin-bottom: 5px;'>
                        <span style='font-size: 0.9rem;'>TRL {trl}</span>
                        <span style='font-size: 0.9rem; color: #666;'>{trl_progress}%</span>
                    </div>
                    <div style='background: #f0f0f0; height: 8px; border-radius: 4px;'>
                        <div style='background: #4CAF50; height: 8px; width: {trl_progress}%; border-radius: 4px;'></div>
                    </div>
                </div>
                """, unsafe_allow_html=True)
    
    with col3:
        st.markdown("### 📅 마일스톤")
        milestones = [
            {"date": "2024-01-15", "title": "TRL 1 완료"},
            {"date": "2024-02-20", "title": "TRL 2 완료"},
            {"date": "2024-03-30", "title": "중간 검토"},
        ]
        
        for milestone in milestones:
            st.markdown(f"""
            <div style='background: white; padding: 15px; border-radius: 8px; margin-bottom: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1); border-left: 4px solid #0058A9;'>
                <div style='color: #666; font-size: 0.9rem; margin-bottom: 5px;'>{milestone['date']}</div>
                <div style='font-weight: 600;'>{milestone['title']}</div>
            </div>
            """, unsafe_allow_html=True)
    
    st.markdown("---")
    
    # 팀 활동 및 문서 공유
    col4, col5 = st.columns(2)
    
    with col4:
        st.markdown("### 👥 팀 활동")
        activities = [
            {"user": "김인수", "action": "문헌 조사 및 분석 완료", "time": "3일 전"},
            {"user": "박영희", "action": "개념 설계도 초안 작성 댓글", "time": "4일 전"},
            {"user": "최진호", "action": "새로운 아이디어 제안 업로드", "time": "6일 전"},
        ]
        
        for activity in activities:
            st.markdown(f"""
            <div style='background: white; padding: 15px; border-radius: 8px; margin-bottom: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'>
                <div style='display: flex; align-items: center; gap: 10px; margin-bottom: 5px;'>
                    <div style='width: 30px; height: 30px; background: #0058A9; border-radius: 50%; display: flex; align-items: center; justify-content: center; color: white; font-weight: 600;'>{activity['user'][0]}</div>
                    <div>
                        <div style='font-weight: 600;'>{activity['user']}님</div>
                        <div style='font-size: 0.9rem; color: #666;'>{activity['action']}</div>
                    </div>
                </div>
                <div style='color: #999; font-size: 0.8rem;'>{activity['time']}</div>
            </div>
            """, unsafe_allow_html=True)
        
        comment_input = st.text_input("댓글을 달아서 협업하세요", placeholder="댓글 입력...", key="team_comment")
        if st.button("💬 댓글 작성", use_container_width=True):
            st.success("댓글이 작성되었습니다!")
    
    with col5:
        st.markdown("### 📄 문서 공유")
        documents = [
            {"name": "기술_개념_제안서.pdf", "type": "PDF", "color": "#F44336"},
            {"name": "문헌조사_결과보고서.docx", "type": "DOCX", "color": "#2196F3"},
            {"name": "프로젝트_타임라인_v2.xlsx", "type": "XLSX", "color": "#4CAF50"},
        ]
        
        for doc in documents:
            st.markdown(f"""
            <div style='background: white; padding: 15px; border-radius: 8px; margin-bottom: 10px; box-shadow: 0 2px 4px rgba(0,0,0,0.1);'>
                <div style='display: flex; align-items: center; gap: 10px;'>
                    <div style='width: 40px; height: 40px; background: {doc['color']}; border-radius: 5px; display: flex; align-items: center; justify-content: center; color: white; font-weight: 600;'>📄</div>
                    <div style='flex: 1;'>
                        <div style='font-weight: 600;'>{doc['name']}</div>
                        <div style='font-size: 0.9rem; color: #666;'>{doc['type']}</div>
                    </div>
                </div>
            </div>
            """, unsafe_allow_html=True)

