"""
파일 관리 시스템
파일 업로드/다운로드, 폴더 체계화, 자동 보완 기능
"""

from pathlib import Path
from typing import List, Dict, Optional, Tuple
import shutil
import json
from datetime import datetime
from .trl_engine import TRLEngine


class FileManager:
    """파일 관리자"""
    
    def __init__(self, trl_engine: TRLEngine, project_name: str, base_path: Optional[str] = None):
        """
        Args:
            trl_engine: TRL 엔진 인스턴스
            project_name: 프로젝트명
            base_path: 기본 경로 (기본값: output/)
        """
        self.trl_engine = trl_engine
        self.project_name = project_name
        
        if base_path is None:
            base_path = Path(__file__).parent.parent / "output" / project_name
        else:
            base_path = Path(base_path) / project_name
        
        self.base_path = base_path
        self.base_path.mkdir(parents=True, exist_ok=True)
        
        # 폴더 구조 정의
        self.folder_structure = self._define_folder_structure()
        self._ensure_folder_structure()
    
    def _define_folder_structure(self) -> Dict:
        """폴더 구조 정의"""
        return {
            "01_TRL_관리": {
                "01_TRL별_보고서": {},
                "02_TRL별_체크리스트": {},
                "03_TRL_진행_이력": {}
            },
            "02_정부지원사업": {
                "01_사업계획서": {},
                "02_중간보고서": {},
                "03_최종보고서": {},
                "04_예산_및_정산": {},
                "05_공문_및_협조요청": {},
                "06_계약서류": {}
            },
            "03_소프트웨어_개발": {
                "01_알고리즘": {},
                "02_코드": {},
                "03_테스트": {},
                "04_문서": {}
            },
            "04_하드웨어_개발": {
                "01_설계도면": {},
                "02_제작자료": {},
                "03_테스트": {},
                "04_문서": {}
            },
            "05_토목_지식": {
                "01_재난_관련_자료": {},
                "02_기술_문서": {},
                "03_참고자료": {}
            },
            "06_협업_자료": {
                "01_회의록": {},
                "02_의사결정": {},
                "03_공유자료": {}
            },
            "07_역할별_작업": {
                "01_선임연구원": {
                    "보고서": {},
                    "파일관리": {}
                },
                "02_개발자": {
                    "소프트웨어": {},
                    "알고리즘": {}
                },
                "03_기획자": {
                    "소프트웨어_기획": {},
                    "정리": {}
                },
                "04_대표": {
                    "총괄": {},
                    "검토": {}
                }
            }
        }
    
    def _ensure_folder_structure(self):
        """폴더 구조 생성"""
        self._create_folders(self.folder_structure, self.base_path)
    
    def _create_folders(self, structure: Dict, parent: Path):
        """재귀적으로 폴더 생성"""
        for folder_name, sub_structure in structure.items():
            folder_path = parent / folder_name
            folder_path.mkdir(exist_ok=True)
            
            if sub_structure:
                self._create_folders(sub_structure, folder_path)
    
    def upload_file(self, file_data: bytes, file_name: str, target_folder: str, trl: Optional[float] = None) -> Path:
        """
        파일 업로드
        
        Args:
            file_data: 파일 데이터 (bytes)
            file_name: 파일명
            target_folder: 대상 폴더 경로 (예: "02_정부지원사업/01_사업계획서")
            trl: TRL 레벨 (선택사항, TRL별 폴더에 저장)
        
        Returns:
            저장된 파일 경로
        """
        if trl:
            # TRL별 폴더에 저장
            target_path = self.base_path / "01_TRL_관리" / f"TRL_{trl}" / target_folder
        else:
            # 일반 폴더에 저장
            target_path = self.base_path / target_folder
        
        target_path.mkdir(parents=True, exist_ok=True)
        
        file_path = target_path / file_name
        file_path.write_bytes(file_data)
        
        # 업로드 이력 기록
        self._log_upload(file_name, target_folder, trl)
        
        return file_path
    
    def download_file(self, file_path: str) -> Tuple[bytes, str]:
        """
        파일 다운로드
        
        Args:
            file_path: 파일 경로 (상대 경로)
        
        Returns:
            (파일 데이터, 파일명)
        """
        full_path = self.base_path / file_path
        if not full_path.exists():
            raise FileNotFoundError(f"파일을 찾을 수 없습니다: {file_path}")
        
        return full_path.read_bytes(), full_path.name
    
    def list_files(self, folder_path: str = "", trl: Optional[float] = None) -> List[Dict]:
        """
        파일 목록 조회
        
        Args:
            folder_path: 폴더 경로 (상대 경로)
            trl: TRL 레벨 (선택사항)
        
        Returns:
            파일 정보 목록
        """
        if trl:
            base = self.base_path / "01_TRL_관리" / f"TRL_{trl}" / folder_path
        else:
            base = self.base_path / folder_path if folder_path else self.base_path
        
        files = []
        if base.exists():
            for item in base.rglob("*"):
                if item.is_file():
                    rel_path = item.relative_to(self.base_path)
                    files.append({
                        'name': item.name,
                        'path': str(rel_path),
                        'size': item.stat().st_size,
                        'modified': datetime.fromtimestamp(item.stat().st_mtime).strftime('%Y-%m-%d %H:%M:%S'),
                        'folder': str(item.parent.relative_to(self.base_path))
                    })
        
        return files
    
    def check_missing_files(self, trl: float) -> List[Dict]:
        """
        부족한 파일 자동 체크 및 생성
        
        Args:
            trl: TRL 레벨
        
        Returns:
            생성된 파일 목록
        """
        required_files = self.trl_engine.get_required_files(trl)
        created_files = []
        
        trl_folder = self.base_path / "01_TRL_관리" / f"TRL_{trl}" / "01_TRL별_보고서"
        trl_folder.mkdir(parents=True, exist_ok=True)
        
        for file_name in required_files:
            file_path = trl_folder / file_name
            if not file_path.exists():
                # 파일 템플릿 생성
                content = self._generate_file_template(file_name, trl)
                file_path.write_text(content, encoding='utf-8')
                created_files.append({
                    'name': file_name,
                    'path': str(file_path.relative_to(self.base_path)),
                    'created': True
                })
        
        return created_files
    
    def _generate_file_template(self, file_name: str, trl: float) -> str:
        """파일 템플릿 생성"""
        trl_info = self.trl_engine.get_trl_info(trl)
        
        return f"""# {file_name}

## 프로젝트 정보
- 프로젝트명: {self.project_name}
- 현재 TRL: {trl}
- TRL 단계: {trl_info.get('name', '') if trl_info else ''}

## 작성 가이드
이 파일은 TRL {trl} 단계에서 필수로 작성해야 하는 문서입니다.

## 내용
(여기에 내용을 작성하세요)

---
생성일: {datetime.now().strftime('%Y년 %m월 %d일')}
"""
    
    def _log_upload(self, file_name: str, folder: str, trl: Optional[float]):
        """업로드 이력 기록"""
        log_file = self.base_path / "업로드_이력.json"
        
        if log_file.exists():
            with open(log_file, 'r', encoding='utf-8') as f:
                logs = json.load(f)
        else:
            logs = []
        
        logs.append({
            'file_name': file_name,
            'folder': folder,
            'trl': trl,
            'uploaded_at': datetime.now().isoformat()
        })
        
        with open(log_file, 'w', encoding='utf-8') as f:
            json.dump(logs, f, ensure_ascii=False, indent=2)
    
    def get_folder_manual(self) -> Dict:
        """폴더 매뉴얼 생성"""
        manual = {
            'structure': self.folder_structure,
            'description': {
                '01_TRL_관리': 'TRL별 보고서, 체크리스트, 진행 이력 관리',
                '02_정부지원사업': '정부지원사업 관련 모든 문서',
                '03_소프트웨어_개발': '소프트웨어 및 알고리즘 개발 자료',
                '04_하드웨어_개발': '하드웨어 설계 및 제작 자료',
                '05_토목_지식': '재난 관련 토목 지식 및 자료',
                '06_협업_자료': '팀원 간 공유 자료',
                '07_역할별_작업': '역할별 작업 폴더'
            }
        }
        return manual

