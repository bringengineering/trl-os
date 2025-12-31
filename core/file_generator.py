"""
파일 구조 자동 생성기
TRL별로 필요한 폴더와 파일 구조를 자동 생성
"""

from pathlib import Path
from typing import List, Optional
from .trl_engine import TRLEngine


class FileGenerator:
    """파일 구조 생성기"""
    
    def __init__(self, trl_engine: TRLEngine):
        """
        Args:
            trl_engine: TRL 엔진 인스턴스
        """
        self.trl_engine = trl_engine
    
    def generate_project_structure(self, project_name: str, trl: float, base_path: Optional[str] = None) -> Path:
        """
        프로젝트 파일 구조 생성
        
        Args:
            project_name: 프로젝트명
            trl: 현재 TRL
            base_path: 기본 경로 (기본값: output/)
        
        Returns:
            생성된 프로젝트 경로
        """
        if base_path is None:
            base_path = Path(__file__).parent.parent / "output"
        else:
            base_path = Path(base_path)
        
        # 프로젝트 폴더명 생성 (예: 프로젝트명_TRL-5.5)
        trl_str = str(trl).replace('.', '_')
        project_folder = base_path / f"{project_name}_TRL-{trl_str}"
        project_folder.mkdir(parents=True, exist_ok=True)
        
        # TRL 정보 가져오기
        trl_info = self.trl_engine.get_trl_info(trl)
        if not trl_info:
            return project_folder
        
        # 기본 폴더 구조 생성
        folders = [
            "01_PoC_시나리오",
            "02_실험데이터",
            "03_공문_및_협조요청",
            "04_예산_및_정산",
            "05_결과보고서",
            "06_참고자료"
        ]
        
        for folder in folders:
            (project_folder / folder).mkdir(exist_ok=True)
        
        # 필수 파일 생성
        required_files = self.trl_engine.get_required_files(trl)
        for file_name in required_files:
            file_path = project_folder / file_name
            if not file_path.exists():
                # 기본 템플릿 내용 작성
                content = self._generate_file_template(file_name, project_name, trl, trl_info)
                file_path.write_text(content, encoding='utf-8')
        
        # README 생성
        readme_path = project_folder / "README.md"
        if not readme_path.exists():
            readme_content = self._generate_readme(project_name, trl, trl_info)
            readme_path.write_text(readme_content, encoding='utf-8')
        
        return project_folder
    
    def _generate_file_template(self, file_name: str, project_name: str, trl: float, trl_info: dict) -> str:
        """파일 템플릿 생성"""
        return f"""# {file_name}

## 프로젝트 정보
- 프로젝트명: {project_name}
- 현재 TRL: {trl}
- TRL 단계: {trl_info.get('name', '')}

## 작성 가이드
이 파일은 TRL {trl} 단계에서 필수로 작성해야 하는 문서입니다.

## 내용
(여기에 내용을 작성하세요)

---
생성일: {Path(__file__).parent.parent}
"""
    
    def _generate_readme(self, project_name: str, trl: float, trl_info: dict) -> str:
        """README 생성"""
        allowed = self.trl_engine.get_allowed_activities(trl)
        prohibited = self.trl_engine.get_prohibited_activities(trl)
        next_target = self.trl_engine.get_next_target(trl)
        
        readme = f"""# {project_name} - TRL {trl}

## 현재 상태
- **TRL 단계**: {trl} - {trl_info.get('name', '')}
- **설명**: {trl_info.get('description', '')}

## 허용 활동
"""
        for activity in allowed:
            readme += f"- ✅ {activity}\n"
        
        readme += "\n## 금지 활동\n"
        for activity in prohibited:
            readme += f"- ❌ {activity}\n"
        
        if next_target:
            readme += f"\n## 다음 목표\n- **목표 TRL**: {next_target}\n"
        
        readme += "\n## 폴더 구조\n"
        readme += """
- `01_PoC_시나리오/`: PoC 시나리오 및 계획
- `02_실험데이터/`: 실험 데이터 및 측정 결과
- `03_공문_및_협조요청/`: 공문 및 협조 요청서
- `04_예산_및_정산/`: 예산 관련 문서
- `05_결과보고서/`: 결과 보고서
- `06_참고자료/`: 참고 자료
"""
        
        return readme

