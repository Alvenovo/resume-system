# -*- coding: utf-8 -*-
import json, re
from typing import Dict, Any

MAP = {
    '男': '男性', '女': '女性',
    '本科': '学士', '学士': '学士', '硕士': '修士', '博士': '博士',
    '共青团员': '共青団員',
    '汉': '漢族',
    '组长': 'リーダー', '组员': 'メンバー', '运动员': '選手',
    '学生会': '学生自治会', '体育部': '体育部',
    '体育部学生会': '体育部学生自治会',
    '校大创': '大学イノベーションプロジェクト',
    '省大创': '省イノベーションプロジェクト',
    '亚太数模竞赛': 'アジア太平洋数学モデリングコンテスト',
    '校运会': '大学運動会',
    '计算机科学与技术': 'コンピュータサイエンス',
    '软件工程': 'ソフトウェア工学',
    '前端开发': 'フロントエンド開発', '后端开发': 'バックエンド開発',
    '小程序': 'ミニプログラム',
    '机器学习': '機械学習', '深度学习': 'ディープラーニング',
    '数据分析': 'データ分析', 'AIGC': 'AIGC',
    '剪映': 'CapCut',
    '普通话': '標準中国語', '二甲证书': '二級甲等証明書',
    '二甲': '二級甲等', '四六级': '四六級',
    '日语能力等级考试': '日本語能力試験', 'n2': 'N2',
    '证书': '証明書', '资格': '資格', '认证': '認証',
    '蓝桥杯': '藍橋杯', '数学建模': '数学モデリング',
    '大学生数学建模竞赛优胜奖': '大学数学モデリングコンテスト優秀賞',
    '负责': '担当', '策划': '企画', '执行': '実施',
    '校园': 'キャンパス', '运动会': '運動会',
    '篮球联赛': 'バスケットボールリーグ',
    '体育': 'スポーツ', '活动': 'イベント',
    '协助': '補助', '宣传': '広報', '部门': '部署',
    '制作': '作成', '海报': 'ポスター', '推文': 'SNS投稿',
    '参与': '参加', '制定': '策定',
    '工作': '業務', '计划': '計画',
    '优化': '最適化', '流程': 'プロセス',
    '筹备': '準備', '效率': '効率', '提升': '向上',
    '引体向上': '懸垂', '长跑': '長距離走',
    '短跑接力': '短距離リレー', '集体赛': '団体戦',
    '团队': 'チーム', '成员': 'メンバー',
    '密切配合': '緊密に連携', '凭借': '活かして',
    '出色': '優れた', '身体素质': '身体能力',
    '协作': '連携', '能力': '能力', '助力': '貢献',
    '三项赛事': '三種目', '斩获': '獲得',
    '校排名': '大学ランキング', '第一': '一位',
    '佳绩': '優秀な成績', '展现': '示す',
    '坚韧': '粘り強さ', '意志品质': '意志力',
    '强烈': '強い', '集体荣誉感': '集団荣誉感',
    '独立完成': '独力で完成',
    '用户界面设计': 'UIデザイン',
    '逻辑': 'ロジック', '开发': '開発', '运用': '活用',
    '框架': 'フレームワーク', '搭建': '構築',
    '平台': 'プラットフォーム', '核心': 'コア',
    '功能模块': '機能モジュール', '实现': '実装',
    '用户注册登录': 'ユーザー登録・ログイン',
    '健身计划定制': 'フィットネスプラン作成',
    '运动数据记录': '運動データ記録',
    '数据存储': 'データ保存', '管理': '管理',
    '数据库查询': 'データベースクエリ',
    '主导': '主導', '微信': 'WeChat', '结合': '統合',
    '原生组件': 'ネイティブコンポーネント',
    '课程展示': 'コース表示',
    '学习进度跟踪': '学習進捗追跡',
    '页面加载速度': 'ページ読み込み速度',
    '整合': '統合', '技术': '技術', '调用': '呼び出し',
    '智能对话模拟': 'インテリジェント対話シミュレーション',
    '个性化': 'パーソナライズ',
    '学习内容生成': '学習コンテンツ生成',
    '用户交互体验': 'ユーザー体験',
    '核心成员': 'コアメンバー',
    '中国': '中国',
    '宠物食品行业': 'ペットフード業界',
    '发展趋势': '発展動向',
    '汇率情景分析': '為替シナリオ分析',
    '课题建模': '課題モデリング', '多种': '複数',
    '数学模型': '数学モデル', '构建': '構築',
    '预测模型': '予測モデル',
    '小时内': '時間以内', '论文撰写': '論文作成',
    '答辩准备': '発表準備', '跨学科': '学際的',
    '解决问题': '問題解決',
    '上进心强': '向上心が強い',
    '沟通协调能力佳': '高いコミュニケーション能力',
    '待人友善': '人当たりが良い',
    '善于察言观色': '状況把握力に優れる',
    '乐于与人交流': '人との交流を楽しむ',
    '工作踏实努力': '勤勉で真面目',
    '热衷接触新事物': '新しいことに積極的',
    '工作认真': '几帳面',
    '善于在工作中发现问题': '問題発見能力が高い',
    '提出': '提案',
    '积极主动': '自発的', '责任心强': '責任感が強い',
    '良好的团队意识': '優れたチームワーク意識',
    '服从领导安排': '上司の指示に従う',
    '及时完成': '期限内に遂行',
    '领导交给的工作': '任された業務',
    '喜欢锻炼身体': '運動習慣あり',
    '养成了吃苦耐劳的能力': '忍耐力と勤勉さを培う',
    '平均绩点': '平均GPA', '获得过': '受賞',
    '一等奖学金': '一等奨学金', '三等奖学金': '三等奨学金',
    '目前就读大二': '現在2年次在学中',
    '个人简历': '履歴書', '基本信息': '基本情報',
    '教育背景': '学歴', '项目经验': 'プロジェクト経験',
    '校园经历': '学内活動', '工作经历': '職歴',
    '技能证书': 'スキル・資格', '自我评价': '自己PR',
    '出生年月': '生年月日', '就读院校': '在学大学',
    '政治面貌': '政治的身分', '籍贯': '出身地',
    '身高': '身長', '民族': '民族',
    '浙江衢州': '浙江省衢州',
    '目前就读': '現在在学中',
    '的': 'の',
    '与': 'と',
    '并': 'かつ',
    '在': 'にて',
    '均': 'すべて',
    '于': 'に',
    '等': 'など',
    '级': '級',
    '场': '回',
    '出': '',
    '使': 'により',
    '校级': '学校級',
    '场校级': '5回以上の学校級',
    '部 门': '部署',
    '5+': '5回以上の',
    '20%': '20%',
    '30%': '30%',
    '1000m': '1000m',
    '16*100m': '16×100m',
    '赛事': '大会',
    '成绩': '成績',
    '出坚韧': '粘り強さを',
    '意志力': '意志力',
    '與': 'と',
    '与团队成员密切配合': 'チームメンバーと緊密に連携',
    '凭借出色的': '優れた',
    '身体素质与': '身体能力と',
    '团队协作能力': 'チームワーク力を',
    '助力团队在': '活かし、チームは',
    '三项赛事中均': '三種目すべてで',
    '斩获校排名第一佳绩': '大学ランキング一位の優秀な成績を獲得',
    '展现出': '示し',
    '坚韧的意志品质与': '粘り強さと',
    '强烈的集体荣誉感': '強い集団荣誉感を',
}

def _translate_text(text):
    if not text: return '該当なし'
    text = str(text).strip()
    if not text: return '該当なし'
    items = sorted(MAP.items(), key=lambda x: -len(x[0]))
    for cn, jp in items:
        if len(cn) > 1 and cn in text:
            text = text.replace(cn, jp)
    return text

def _ensure(v, d='該当なし'):
    if v is None or (isinstance(v, str) and not v.strip()):
        return d
    if isinstance(v, list) and len(v) == 0:
        return [d]
    return v

def translate_resume_locally(data):
    result = {'basic_info':{}, 'education':[], 'work_experience':[],
              'skills':[], 'certificates':[], 'projects':[]}
    bi = data.get('basic_info', {})
    for key in ['name','gender','age','birth_date','phone','email','address',
                'current_position','education_level','school','height','nation','political_status']:
        val = bi.get(key, '')
        if key in ('name','phone','email'):
            result['basic_info'][key] = str(val) if val else '該当なし'
        elif key == 'gender':
            result['basic_info'][key] = '男性' if val == '男' else ('女性' if val == '女' else _translate_text(str(val)))
        else:
            result['basic_info'][key] = _translate_text(str(val)) if val else '該当なし'

    for edu in data.get('education', []):
        e = {}
        for k in ['school','major','degree','start_date','end_date']:
            v = edu.get(k, '')
            if k in ('start_date','end_date'):
                e[k] = v if v else '該当なし'
            else:
                e[k] = _translate_text(str(v)) if v else '該当なし'
        result['education'].append(e)
    if not result['education']:
        result['education'] = [{'school':'該当なし','major':'該当なし','degree':'該当なし','start_date':'該当なし','end_date':'該当なし'}]

    for w in data.get('work_experience', []):
        wj = {}
        for k in ['company','position','start_date','end_date','description']:
            v = w.get(k, '')
            if k in ('start_date','end_date'):
                wj[k] = v if v else '該当なし'
            else:
                wj[k] = _translate_text(str(v)) if v else '該当なし'
        result['work_experience'].append(wj)
    if not result['work_experience']:
        result['work_experience'] = [{'company':'該当なし','position':'該当なし','start_date':'該当なし','end_date':'該当なし','description':'該当なし'}]

    for p in data.get('projects', []):
        pj = {}
        for k in ['name','role','start_date','end_date','description']:
            v = p.get(k, '')
            if k in ('start_date','end_date'):
                pj[k] = v if v else '該当なし'
            else:
                pj[k] = _translate_text(str(v)) if v else '該当なし'
        result['projects'].append(pj)
    if not result['projects']:
        result['projects'] = [{'name':'該当なし','role':'該当なし','start_date':'該当なし','end_date':'該当なし','description':'該当なし'}]

    result['skills'] = [_translate_text(s) for s in data.get('skills', [])]
    if not result['skills']:
        result['skills'] = ['該当なし']

    for c in data.get('certificates', []):
        if isinstance(c, dict):
            name = c.get('name', '')
            result['certificates'].append({'name': _translate_text(name) if name else '該当なし', 'date': c.get('date', '') or '該当なし'})
        else:
            result['certificates'].append({'name': _translate_text(str(c)), 'date': '該当なし'})
    if not result['certificates']:
        result['certificates'] = [{'name': '該当なし', 'date': '該当なし'}]

    se = data.get('self_evaluation', '')
    if se:
        if isinstance(se, list): se = ' '.join(se)
        result['self_evaluation'] = [_translate_text(str(se))]
    else:
        result['self_evaluation'] = ['該当なし']

    return result

async def translate_via_dify(data, dify_base_url, dify_api_key):
    try:
        import httpx
        async with httpx.AsyncClient(timeout=120.0) as client:
            resp = await client.post(
                f'{dify_base_url}/workflows/run',
                headers={'Authorization': f'Bearer {dify_api_key}', 'Content-Type': 'application/json'},
                json={'inputs': {'resume_json': json.dumps(data, ensure_ascii=False)},
                      'response_mode': 'blocking', 'user': 'resume-system'},
            )
            resp.raise_for_status()
            r = resp.json()
            out = r.get('data', {}).get('outputs', {})
            if 'translated_json' in out:
                return json.loads(out['translated_json'])
            return out
    except:
        return translate_resume_locally(data)
