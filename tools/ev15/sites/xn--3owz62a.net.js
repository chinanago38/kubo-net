// 空母.net：<header class="site"><div class="wrap">。実況は /jikkyo/ の1枚。GitHub の控え（kubo-net）の tools/ev15/ に同じ物を置く（作り直しのたびに付く・直したら写す）
const { P, KISEI, HINODE, HAKONE } = require('./_k.js'), J = '/jikkyo/';
const us = P('⚓', '/us/=米空母の一覧 /us/gw/=ジョージ・ワシントン /us/kazu/=空母の数');
const ki = P('✈️', '/us/superhornet/=スーパーホーネット /us/growler/=グラウラー /us/e2hawkeye/=ホークアイ /us/mh60seahawk/=シーホーク /us/mq25stingray/=MQ-25 /us/aim9x/=AIM-9X /us/essm/=ESSM /us/closein/=ファランクス');
const cn = P('🌏', '/cn/=中国の空母');
const jk = P('📡', '/jikkyo/=実況タイムライン');
const G = (o) => ({ c: '#163d6b', l: J + '#jk-log', f: J + '#jk-now', fn: '速報（いまどこ）', h: [J, ['いまの', '実況']], ...o });
module.exports = {
  host: 'xn--3owz62a.net', home: ['空母', 'TOP'], c: '#163d6b', list: [J, '実況タイムライン', ['いまの', '実況']], one: 1, done: 1, tocTop: 1, still: 1,
  auto: [[/いまどこ|現在/, 'いまどこ'], [/実況|最新/, '実況'], [/基本|要目/, '基本'], [/一覧|早見/, '一覧'], [/航空団|艦載/, '艦載機'], [/質問/, '質問']],
  header: /<header class="site">[\s\S]*?<\/header>/, nav: /<nav class="global">[\s\S]*?<\/nav>/,
  more: [['/us/kazu/', '空母の数'], ['/operator/', '運営者情報']],
  ev: [KISEI, HINODE, HAKONE],
  live: J + '#jk-log', flash: J + '#jk-now', liveIds: ['jk-log'], flashIds: ['jk-now'],
  g: [
    G({ n: '中国の空母', m: '中国の空母', r: '^/cn/', t: ['/cn/', ['中国の', '空母']], s: [['中国の空母', cn], ['実況', jk], ['アメリカの空母', us]] }),
    G({ n: 'ジョージ・ワシントン', m: 'このページの中身', r: '^/us/gw/', t: ['/us/gw/', ['GWの', '現在地']], s: [['アメリカの空母', us], ['艦載機と装備', ki], ['中国の空母', cn], ['実況', jk]] }),
    G({ n: '空母', m: '空母の一覧', r: '.', t: ['/us/', ['米空母の', '一覧']], s: [['アメリカの空母', us], ['艦載機と装備', ki], ['中国の空母', cn], ['実況', jk]] }),
  ],
  css: require('../hdr.js')({ h: 'header.site>.wrap', o: 'header.site', b: '.logo', i: '', bg: '#163d6b', w: 980, more: 'html body header.site .logo{color:#fff!important;font-size:1.3rem!important;overflow:visible!important;white-space:nowrap}' }),
};
