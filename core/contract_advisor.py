"""
수주 가능성 판단 로직
TRL별로 어떤 계약이 가능한지 판단
"""

from typing import Dict, List
from .trl_engine import TRLEngine


class ContractAdvisor:
    """계약 조언가"""
    
    def __init__(self, trl_engine: TRLEngine):
        """
        Args:
            trl_engine: TRL 엔진 인스턴스
        """
        self.trl_engine = trl_engine
    
    def check_contract_feasibility(self, trl: float, contract_type: str) -> Dict:
        """
        계약 가능성 확인
        
        Args:
            trl: 현재 TRL
            contract_type: 계약 유형
        
        Returns:
            판단 결과 딕셔너리
        """
        advice = self.trl_engine.get_contract_advice(trl, contract_type)
        
        result = {
            'allowed': advice.get('allowed', False),
            'contract_type': contract_type,
            'current_trl': trl,
            'message': '',
            'recommendation': '',
            'risk_level': 'low'
        }
        
        if advice.get('allowed'):
            result['message'] = f"✅ TRL {trl}에서 {contract_type} 계약 가능"
            result['recommendation'] = advice.get('note', '계약 가능합니다')
            result['risk_level'] = 'low'
        else:
            result['message'] = f"❌ TRL {trl}에서 {contract_type} 계약 불가 또는 위험"
            result['recommendation'] = advice.get('reason', '계약이 위험합니다')
            
            # 위험도 계산
            if trl < 5:
                result['risk_level'] = 'high'
            elif trl < 6:
                result['risk_level'] = 'medium'
            else:
                result['risk_level'] = 'low'
        
        return result
    
    def get_recommended_contracts(self, trl: float) -> List[Dict]:
        """
        추천 계약 유형 목록
        
        Args:
            trl: 현재 TRL
        
        Returns:
            추천 계약 목록
        """
        contract_types = ['연구과제', '시범사업', '용역', '조달']
        recommendations = []
        
        for contract_type in contract_types:
            advice = self.trl_engine.get_contract_advice(trl, contract_type)
            if advice.get('allowed'):
                recommendations.append({
                    'type': contract_type,
                    'recommended': True,
                    'note': advice.get('note', '')
                })
            else:
                recommendations.append({
                    'type': contract_type,
                    'recommended': False,
                    'reason': advice.get('reason', '')
                })
        
        return recommendations
    
    def get_contract_guidance(self, trl: float) -> str:
        """
        계약 가이드라인 텍스트 생성
        
        Args:
            trl: 현재 TRL
        
        Returns:
            가이드라인 텍스트
        """
        recommendations = self.get_recommended_contracts(trl)
        
        text = f"## TRL {trl} 계약 가이드라인\n\n"
        
        for rec in recommendations:
            if rec['recommended']:
                text += f"✅ **{rec['type']}**: {rec['note']}\n"
            else:
                text += f"❌ **{rec['type']}**: {rec['reason']}\n"
        
        return text

