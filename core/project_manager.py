"""
프로젝트 관리 시스템
다중 프로젝트 관리 및 역할별 권한 관리
"""

from pathlib import Path
from typing import Dict, List, Optional
import json
from datetime import datetime
from .trl_engine import TRLEngine


class ProjectManager:
    """프로젝트 관리자"""
    
    def __init__(self, trl_engine: TRLEngine, base_path: Optional[str] = None):
        """
        Args:
            trl_engine: TRL 엔진 인스턴스
            base_path: 기본 경로 (기본값: output/)
        """
        self.trl_engine = trl_engine
        
        if base_path is None:
            base_path = Path(__file__).parent.parent / "output"
        else:
            base_path = Path(base_path)
        
        self.base_path = base_path
        self.base_path.mkdir(parents=True, exist_ok=True)
        
        self.projects_file = self.base_path / "projects.json"
        self.projects = self._load_projects()
    
    def _load_projects(self) -> Dict:
        """프로젝트 목록 로드"""
        if self.projects_file.exists():
            with open(self.projects_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def _save_projects(self):
        """프로젝트 목록 저장"""
        with open(self.projects_file, 'w', encoding='utf-8') as f:
            json.dump(self.projects, f, ensure_ascii=False, indent=2)
    
    def create_project(self, project_name: str, description: str = "", initial_trl: float = 1.0) -> Dict:
        """
        새 프로젝트 생성
        
        Args:
            project_name: 프로젝트명
            description: 프로젝트 설명
            initial_trl: 초기 TRL
        
        Returns:
            프로젝트 정보
        """
        project = {
            'name': project_name,
            'description': description,
            'current_trl': initial_trl,
            'created_at': datetime.now().isoformat(),
            'updated_at': datetime.now().isoformat(),
            'members': [],
            'roles': {
                '선임연구원': [],
                '개발자': [],
                '기획자': [],
                '대표': []
            }
        }
        
        self.projects[project_name] = project
        self._save_projects()
        
        return project
    
    def get_project(self, project_name: str) -> Optional[Dict]:
        """프로젝트 정보 조회"""
        return self.projects.get(project_name)
    
    def list_projects(self) -> List[Dict]:
        """프로젝트 목록 조회"""
        return list(self.projects.values())
    
    def update_project_trl(self, project_name: str, new_trl: float):
        """프로젝트 TRL 업데이트"""
        if project_name in self.projects:
            self.projects[project_name]['current_trl'] = new_trl
            self.projects[project_name]['updated_at'] = datetime.now().isoformat()
            self._save_projects()
    
    def add_member(self, project_name: str, member_name: str, role: str):
        """
        프로젝트 멤버 추가
        
        Args:
            project_name: 프로젝트명
            member_name: 멤버명
            role: 역할 (선임연구원, 개발자, 기획자, 대표)
        """
        if project_name in self.projects:
            if role in self.projects[project_name]['roles']:
                if member_name not in self.projects[project_name]['roles'][role]:
                    self.projects[project_name]['roles'][role].append(member_name)
                if member_name not in self.projects[project_name]['members']:
                    self.projects[project_name]['members'].append(member_name)
                self._save_projects()
    
    def get_role_tasks(self, role: str, trl: float) -> List[Dict]:
        """
        역할별 작업 목록
        
        Args:
            role: 역할
            trl: TRL 레벨
        
        Returns:
            작업 목록
        """
        trl_info = self.trl_engine.get_trl_info(trl)
        if not trl_info:
            return []
        
        tasks = []
        
        if role == "선임연구원":
            # 보고서 작성, 파일 관리
            required_files = self.trl_engine.get_required_files(trl)
            for file_name in required_files:
                tasks.append({
                    'type': '보고서_작성',
                    'file': file_name,
                    'priority': 'high'
                })
            tasks.append({
                'type': '파일_관리',
                'description': '프로젝트 파일 체계화 및 관리',
                'priority': 'high'
            })
        
        elif role == "개발자":
            # 소프트웨어/알고리즘 개발
            allowed = self.trl_engine.get_allowed_activities(trl)
            for activity in allowed:
                if '알고리즘' in activity or '소프트웨어' in activity or '개발' in activity:
                    tasks.append({
                        'type': '개발',
                        'activity': activity,
                        'priority': 'high'
                    })
        
        elif role == "기획자":
            # 소프트웨어 기획 및 정리
            tasks.append({
                'type': '기획',
                'description': '소프트웨어 개발 계획 수립',
                'priority': 'high'
            })
            tasks.append({
                'type': '정리',
                'description': '개발 문서 정리 및 관리',
                'priority': 'medium'
            })
        
        elif role == "대표":
            # 총괄 및 검토
            tasks.append({
                'type': '총괄',
                'description': '프로젝트 전체 진행 상황 관리',
                'priority': 'high'
            })
            tasks.append({
                'type': '검토',
                'description': '주요 문서 및 결정사항 검토',
                'priority': 'high'
            })
        
        return tasks

