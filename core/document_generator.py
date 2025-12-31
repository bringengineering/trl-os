"""
문서 자동 생성기
사업계획서, PoC 보고서, 공문 문구 등 자동 생성
"""

from pathlib import Path
from typing import Dict, Optional
from datetime import datetime
from .trl_engine import TRLEngine


class DocumentGenerator:
    """문서 생성기"""
    
    def __init__(self, trl_engine: TRLEngine):
        """
        Args:
            trl_engine: TRL 엔진 인스턴스
        """
        self.trl_engine = trl_engine
        self.templates_dir = Path(__file__).parent.parent / "data" / "templates"
        self.templates_dir.mkdir(parents=True, exist_ok=True)
    
    def generate_poc_report(self, project_name: str, trl: float, project_info: Dict) -> str:
        """
        PoC 보고서 생성
        
        Args:
            project_name: 프로젝트명
            trl: 현재 TRL
            project_info: 프로젝트 정보
        
        Returns:
            보고서 내용
        """
        trl_info = self.trl_engine.get_trl_info(trl)
        
        report = f"""# {project_name} PoC 보고서

## 1. 프로젝트 개요
- **프로젝트명**: {project_name}
- **현재 TRL**: {trl}
- **TRL 단계**: {trl_info.get('name', '') if trl_info else ''}
- **작성일**: {datetime.now().strftime('%Y년 %m월 %d일')}

## 2. PoC 목적
{project_info.get('poc_purpose', '(PoC 목적을 작성하세요)')}

## 3. 실험 환경
{project_info.get('experiment_env', '(실험 환경을 작성하세요)')}

## 4. 실험 결과
{project_info.get('experiment_results', '(실험 결과를 작성하세요)')}

## 5. 성능 지표
{project_info.get('performance_metrics', '(성능 지표를 작성하세요)')}

## 6. 향후 계획
- **다음 목표 TRL**: {self.trl_engine.get_next_target(trl) or 'N/A'}
- **향후 계획**: {project_info.get('future_plan', '(향후 계획을 작성하세요)')}

## 7. 결론
{project_info.get('conclusion', '(결론을 작성하세요)')}

---
작성자: {project_info.get('author', '')}
검토자: {project_info.get('reviewer', '')}
"""
        return report
    
    def generate_business_plan(self, project_name: str, trl: float, project_info: Dict) -> str:
        """
        사업계획서 생성
        
        Args:
            project_name: 프로젝트명
            trl: 현재 TRL
            project_info: 프로젝트 정보
        
        Returns:
            사업계획서 내용
        """
        trl_info = self.trl_engine.get_trl_info(trl)
        
        plan = f"""# {project_name} 사업계획서

## 1. 사업 개요
- **사업명**: {project_name}
- **현재 기술 성숙도**: TRL {trl} ({trl_info.get('name', '') if trl_info else ''})
- **작성일**: {datetime.now().strftime('%Y년 %m월 %d일')}

## 2. 기술 현황
{project_info.get('tech_status', '(기술 현황을 작성하세요)')}

## 3. 시장 분석
{project_info.get('market_analysis', '(시장 분석을 작성하세요)')}

## 4. 사업 모델
{project_info.get('business_model', '(사업 모델을 작성하세요)')}

## 5. 예산 계획
{project_info.get('budget_plan', '(예산 계획을 작성하세요)')}

## 6. 일정 계획
{project_info.get('schedule', '(일정 계획을 작성하세요)')}

## 7. 기대 효과
{project_info.get('expected_effect', '(기대 효과를 작성하세요)')}

---
작성자: {project_info.get('author', '')}
"""
        return plan
    
    def generate_official_letter(self, project_name: str, trl: float, letter_info: Dict) -> str:
        """
        공문 문구 생성
        
        Args:
            project_name: 프로젝트명
            trl: 현재 TRL
            letter_info: 공문 정보
        
        Returns:
            공문 내용
        """
        letter = f"""[공문 제목]
{letter_info.get('title', '협조 요청')}

[수신처]
{letter_info.get('recipient', '(수신처를 작성하세요)')}

[본문]

안녕하십니까.

{project_name} 프로젝트와 관련하여 아래와 같이 협조를 요청드립니다.

**프로젝트 개요**
- 프로젝트명: {project_name}
- 현재 TRL: {trl}
- 요청 사항: {letter_info.get('request', '(요청 사항을 작성하세요)')}

{letter_info.get('details', '(상세 내용을 작성하세요)')}

협조 부탁드립니다.

[발신처]
{letter_info.get('sender', '(발신처를 작성하세요)')}
{datetime.now().strftime('%Y년 %m월 %d일')}
"""
        return letter
    
    def generate_budget_change_request(self, project_name: str, change_info: Dict) -> str:
        """
        예산 변경 요청서 생성
        
        Args:
            project_name: 프로젝트명
            change_info: 변경 정보
        
        Returns:
            예산 변경 요청서 내용
        """
        request = f"""# 예산 변경 요청서

## 1. 프로젝트 정보
- **프로젝트명**: {project_name}
- **요청일**: {datetime.now().strftime('%Y년 %m월 %d일')}

## 2. 변경 사유
{change_info.get('reason', '(변경 사유를 작성하세요)')}

## 3. 변경 내역
{change_info.get('changes', '(변경 내역을 작성하세요)')}

## 4. 변경 전후 비교
{change_info.get('comparison', '(변경 전후 비교를 작성하세요)')}

## 5. 기대 효과
{change_info.get('expected_effect', '(기대 효과를 작성하세요)')}

---
작성자: {change_info.get('author', '')}
"""
        return request

