"""
TRL 1 단계 상세 내용 관리
25개 큰 틀, 1,500개 이상 세부 항목 관리
"""

import yaml
from pathlib import Path
from typing import Dict, List, Optional


class TRL1ContentManager:
    """TRL 1 단계 상세 내용 관리자"""
    
    def __init__(self, content_file: Optional[str] = None):
        """
        Args:
            content_file: TRL 1 상세 내용 YAML 파일 경로
        """
        if content_file is None:
            content_file = Path(__file__).parent.parent / "data" / "trl1_detailed_content.yaml"
        
        self.content_file = Path(content_file)
        self.content = self._load_content()
    
    def _load_content(self) -> Dict:
        """TRL 1 상세 내용 로드"""
        if not self.content_file.exists():
            return {}
        
        try:
            with open(self.content_file, 'r', encoding='utf-8') as f:
                content = yaml.safe_load(f)
                if content is None:
                    return {}
                return content
        except Exception as e:
            # 에러는 상위에서 처리
            return {}
    
    def get_all_categories(self) -> List[Dict]:
        """모든 카테고리 목록 반환"""
        if not self.content:
            return []
        
        trl1_data = self.content.get('trl_1', {})
        if not trl1_data:
            return []
        
        categories = trl1_data.get('categories', {})
        if not categories:
            return []
        
        result = []
        for key, value in categories.items():
            if isinstance(value, dict):
                result.append({
                    'key': key,
                    'title': value.get('title', ''),
                    'description': value.get('description', ''),
                    'detail_file': value.get('detail_file', ''),
                    'items_count': value.get('items_count', 0),
                    'responsible': value.get('responsible', ''),
                    'duration': value.get('duration', '')
                })
        
        return result
    
    def get_category_detail(self, category_key: str) -> Optional[Dict]:
        """특정 카테고리 상세 정보"""
        trl1_data = self.content.get('trl_1', {})
        categories = trl1_data.get('categories', {})
        return categories.get(category_key)
    
    def get_detail_file_path(self, category_key: str) -> Optional[Path]:
        """상세 파일 경로 반환"""
        category = self.get_category_detail(category_key)
        if category and 'detail_file' in category:
            # output 폴더에 저장
            base_path = Path(__file__).parent.parent / "output"
            return base_path / category['detail_file']
        return None
    
    def ensure_detail_file(self, category_key: str, project_name: str) -> Path:
        """상세 파일이 없으면 생성"""
        category = self.get_category_detail(category_key)
        if not category:
            raise ValueError(f"카테고리 '{category_key}'를 찾을 수 없습니다.")
        
        file_path = self.get_detail_file_path(category_key)
        if file_path is None:
            file_path = Path(__file__).parent.parent / "output" / f"TRL1_{category_key}.md"
        
        # 프로젝트별 폴더에 저장
        project_path = Path(__file__).parent.parent / "output" / project_name / "01_TRL_관리" / "TRL_1.0"
        project_path.mkdir(parents=True, exist_ok=True)
        file_path = project_path / category.get('detail_file', f"TRL1_{category_key}.md")
        
        # 파일이 없으면 템플릿 생성
        if not file_path.exists():
            self._create_detail_file_template(file_path, category)
        
        return file_path
    
    def _create_detail_file_template(self, file_path: Path, category: Dict):
        """상세 파일 템플릿 생성"""
        template = f"""# {category.get('title', '')}

## 개요
{category.get('description', '')}

## 세부 조사 항목
- 총 항목 수: {category.get('items_count', 0)}개

## 주요 항목
"""
        key_items = category.get('key_items', [])
        for item in key_items:
            template += f"- {item}\n"
        
        template += f"""
## 수집 데이터
"""
        data_collection = category.get('data_collection', {})
        for key, value in data_collection.items():
            template += f"- **{key}**: {value}\n"
        
        template += f"""
## 담당
{category.get('responsible', '')}

## 기간
{category.get('duration', '')}

## 하위 카테고리
"""
        subcategories = category.get('subcategories', {})
        for key, value in subcategories.items():
            template += f"- **{key}**: {value}\n"
        
        template += """
---
## 상세 내용 작성

(여기에 상세 내용을 작성하세요)

"""
        file_path.write_text(template, encoding='utf-8')

