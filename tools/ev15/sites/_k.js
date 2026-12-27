'use strict';
// 共通の小道具：P(印,'道=名前 道=名前') と よその行事
exports.P = (i, s) => s.trim().split(/\s+/).map((x) => { const [u, n] = x.split('='); return [u, i, n.replace(/_/g, ' ')]; });
exports.KISEI = ['202701050000', '〜1/4', '帰省ラッシュ', 'https://chinanago.jp/live/kisei/', '20261227'];
exports.HINODE = ['202701020000', '元日', '初日の出', 'https://xn--lcs7et56bnhb.jp/hatsuhinode-2027/', '20270101'];
exports.HAKONE = ['202701040000', '1/2・3', '箱根駅伝', 'https://seikarelay.com/hakone-ekiden-2027/', '20270102'];
