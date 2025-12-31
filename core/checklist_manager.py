"""
체크리스트 관리 시스템
TRL별 체크리스트 관리 및 진척도 계산
"""

from typing import Dict, List, Optional, Tuple
from pathlib import Path
import json
from .trl_engine import TRLEngine


class ChecklistManager:
    """체크리스트 관리자"""
    
    def __init__(self, trl_engine: TRLEngine, project_name: str):
        """
        Args:
            trl_engine: TRL 엔진 인스턴스
            project_name: 프로젝트명
        """
        self.trl_engine = trl_engine
        self.project_name = project_name
        self.checklist_file = Path(__file__).parent.parent / "output" / f"{project_name}_checklist.json"
        self.checklist_data = self._load_checklist()
    
    def _load_checklist(self) -> Dict:
        """체크리스트 로드"""
        if self.checklist_file.exists():
            with open(self.checklist_file, 'r', encoding='utf-8') as f:
                return json.load(f)
        return {}
    
    def _save_checklist(self):
        """체크리스트 저장"""
        self.checklist_file.parent.mkdir(parents=True, exist_ok=True)
        with open(self.checklist_file, 'w', encoding='utf-8') as f:
            json.dump(self.checklist_data, f, ensure_ascii=False, indent=2)
    
    def get_checklist(self, trl: float) -> List[Dict]:
        """
        TRL별 체크리스트 가져오기
        
        Args:
            trl: TRL 레벨
        
        Returns:
            체크리스트 항목 목록
        """
        trl_str = str(trl)
        
        # 기본 체크리스트 생성
        trl_info = self.trl_engine.get_trl_info(trl)
        if not trl_info:
            return []
        
        # 저장된 체크리스트가 있으면 사용, 없으면 새로 생성
        if trl_str not in self.checklist_data:
            self.checklist_data[trl_str] = self._generate_default_checklist(trl, trl_info)
            self._save_checklist()
        
        return self.checklist_data[trl_str]
    
    def _generate_default_checklist(self, trl: float, trl_info: Dict) -> List[Dict]:
        """기본 체크리스트 생성"""
        checklist = []
        
        # 필수 파일 체크리스트
        required_files = self.trl_engine.get_required_files(trl)
        for file_name in required_files:
            checklist.append({
                'id': f'file_{file_name}',
                'category': '필수 파일',
                'item': f'{file_name} 작성 완료',
                'completed': False,
                'required': True
            })
        
        # 허용 활동 체크리스트 (선택)
        allowed_activities = self.trl_engine.get_allowed_activities(trl)
        for activity in allowed_activities[:3]:  # 상위 3개만
            checklist.append({
                'id': f'activity_{activity}',
                'category': '권장 활동',
                'item': activity,
                'completed': False,
                'required': False
            })
        
        return checklist
    
    def update_item(self, trl: float, item_id: str, completed: bool):
        """
        체크리스트 항목 업데이트
        
        Args:
            trl: TRL 레벨
            item_id: 항목 ID
            completed: 완료 여부
        """
        trl_str = str(trl)
        checklist = self.get_checklist(trl)
        
        for item in checklist:
            if item['id'] == item_id:
                item['completed'] = completed
                break
        
        self.checklist_data[trl_str] = checklist
        self._save_checklist()
    
    def get_progress(self, trl: float) -> Dict:
        """
        진척도 계산
        
        Args:
            trl: TRL 레벨
        
        Returns:
            진척도 정보
        """
        checklist = self.get_checklist(trl)
        
        if not checklist:
            return {
                'total': 0,
                'completed': 0,
                'required_total': 0,
                'required_completed': 0,
                'progress_percent': 0,
                'required_progress_percent': 0
            }
        
        total = len(checklist)
        completed = sum(1 for item in checklist if item['completed'])
        
        required_items = [item for item in checklist if item.get('required', False)]
        required_total = len(required_items)
        required_completed = sum(1 for item in required_items if item['completed'])
        
        progress_percent = (completed / total * 100) if total > 0 else 0
        required_progress_percent = (required_completed / required_total * 100) if required_total > 0 else 0
        
        return {
            'total': total,
            'completed': completed,
            'required_total': required_total,
            'required_completed': required_completed,
            'progress_percent': round(progress_percent, 1),
            'required_progress_percent': round(required_progress_percent, 1)
        }
    
    def can_proceed_to_next(self, trl: float) -> Tuple[bool, str]:
        """
        다음 TRL로 진행 가능 여부
        
        Args:
            trl: 현재 TRL
        
        Returns:
            (진행 가능 여부, 메시지)
        """
        progress = self.get_progress(trl)
        
        if progress['required_progress_percent'] < 80:
            return False, f"필수 항목 완료율이 {progress['required_progress_percent']}%입니다. 80% 이상 필요합니다."
        
        return True, "다음 TRL로 진행 가능합니다"

