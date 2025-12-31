"""
TRL 규칙 엔진
TRL별 규칙을 로드하고 판단하는 핵심 로직
"""

import yaml
from pathlib import Path
from typing import Dict, List, Optional, Any, Tuple


class TRLEngine:
    """TRL 규칙 엔진"""
    
    def __init__(self, rules_file: Optional[str] = None):
        """
        Args:
            rules_file: TRL 규칙 YAML 파일 경로 (기본값: data/trl_rules.yaml)
        """
        if rules_file is None:
            rules_file = Path(__file__).parent.parent / "data" / "trl_rules.yaml"
        
        self.rules_file = Path(rules_file)
        self.rules = self._load_rules()
    
    def _load_rules(self) -> Dict:
        """TRL 규칙 로드"""
        with open(self.rules_file, 'r', encoding='utf-8') as f:
            return yaml.safe_load(f)
    
    def get_trl_info(self, trl: float) -> Optional[Dict]:
        """
        TRL 정보 조회
        
        Args:
            trl: TRL 레벨 (예: 5.5)
        
        Returns:
            TRL 정보 딕셔너리 또는 None
        """
        trl_levels = self.rules.get('trl_levels', {})
        
        # 여러 형식으로 시도: 1.0, "1.0", 1, "1"
        trl_str = str(trl)
        trl_int = int(trl) if trl.is_integer() else None
        
        # 먼저 문자열 키로 시도
        if trl_str in trl_levels:
            return trl_levels[trl_str]
        
        # 정수 키로 시도 (1.0 -> 1)
        if trl_int is not None and trl_int in trl_levels:
            return trl_levels[trl_int]
        
        # 모든 키를 순회하며 float 비교
        for key, value in trl_levels.items():
            try:
                key_float = float(key)
                if abs(key_float - trl) < 0.01:  # 부동소수점 오차 허용
                    return value
            except (ValueError, TypeError):
                continue
        
        return None
    
    def get_allowed_activities(self, trl: float) -> List[str]:
        """허용 활동 목록"""
        info = self.get_trl_info(trl)
        if info:
            return info.get('allowed_activities', [])
        return []
    
    def get_prohibited_activities(self, trl: float) -> List[str]:
        """금지 활동 목록"""
        info = self.get_trl_info(trl)
        if info:
            return info.get('prohibited_activities', [])
        return []
    
    def get_required_files(self, trl: float) -> List[str]:
        """필수 파일 목록"""
        info = self.get_trl_info(trl)
        if info:
            return info.get('required_files', [])
        return []
    
    def get_next_target(self, trl: float) -> Optional[float]:
        """다음 목표 TRL"""
        info = self.get_trl_info(trl)
        if info:
            next_val = info.get('next_target')
            if next_val is not None:
                return float(next_val)
        return None
    
    def check_activity_allowed(self, trl: float, activity: str) -> Tuple[bool, str]:
        """
        활동 허용 여부 확인
        
        Args:
            trl: 현재 TRL
            activity: 확인할 활동
        
        Returns:
            (허용 여부, 이유)
        """
        allowed = self.get_allowed_activities(trl)
        prohibited = self.get_prohibited_activities(trl)
        
        if activity in prohibited:
            return False, f"TRL {trl} 단계에서는 '{activity}' 금지"
        
        if activity in allowed:
            return True, f"TRL {trl} 단계에서 '{activity}' 허용"
        
        return None, f"'{activity}'에 대한 명시적 규칙 없음"
    
    def get_contract_advice(self, trl: float, contract_type: str) -> Dict:
        """
        계약 유형별 조언
        
        Args:
            trl: 현재 TRL
            contract_type: 계약 유형 (연구과제, 용역, 조달, 시범사업)
        
        Returns:
            조언 딕셔너리
        """
        info = self.get_trl_info(trl)
        if not info:
            return {
                'allowed': False,
                'reason': f'TRL {trl} 정보 없음'
            }
        
        advice_list = info.get('contract_advice', [])
        for advice in advice_list:
            if advice.get('type') == contract_type:
                return advice
        
        return {
            'allowed': False,
            'reason': f'TRL {trl}에서 {contract_type}에 대한 조언 없음'
        }
    
    def get_all_trl_levels(self) -> List[float]:
        """모든 TRL 레벨 목록"""
        levels = []
        for key in self.rules.get('trl_levels', {}).keys():
            try:
                levels.append(float(key))
            except ValueError:
                continue
        return sorted(levels)
    
    def validate_trl_progression(self, current_trl: float, target_trl: float) -> Tuple[bool, str]:
        """
        TRL 진행 검증 (점프 방지)
        
        Args:
            current_trl: 현재 TRL
            target_trl: 목표 TRL
        
        Returns:
            (유효 여부, 메시지)
        """
        if target_trl <= current_trl:
            return False, f"목표 TRL({target_trl})은 현재 TRL({current_trl})보다 높아야 합니다"
        
        all_levels = self.get_all_trl_levels()
        current_idx = None
        target_idx = None
        
        for i, level in enumerate(all_levels):
            if abs(level - current_trl) < 0.01:
                current_idx = i
            if abs(level - target_trl) < 0.01:
                target_idx = i
        
        if current_idx is None or target_idx is None:
            return False, "TRL 레벨을 찾을 수 없습니다"
        
        if target_idx - current_idx > 1:
            return False, f"TRL 점프 위험: {current_trl} → {target_trl} (중간 단계 건너뜀)"
        
        return True, "유효한 TRL 진행입니다"

