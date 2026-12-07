# -*- coding: utf-8 -*-
"""题库加「顾虑接住」专项主观 6 题（Q51-Q56），场景判级顺延为 Q57-Q61。

幂等：<!--GUOLV-B/E--> 包块，重跑先摘后插；场景题号按出现顺序重排。
所有题干与老师原话都取自 _状态/_成交池.json 的真实来回，未改写。
"""
import hashlib
import io
import os
import re
import sys

sys.stdout.reconfigure(encoding="utf-8")

HERE = os.path.dirname(os.path.dirname(os.path.abspath(__file__)))
P = os.path.join(HERE, "定级探需题库(选题用).html")
B, E = "<!--GUOLV-B-->", "<!--GUOLV-E-->"

BLOCK = B + '''
  <h2 class="sec">五、顾虑接住 6 题 <span>CATCH THE OBJECTION</span></h2>
  <p class="sechint">这六题只练一个动作：客户把顾虑递过来之后，你下一句说什么。三步——<b>① 先问，不解释</b>；<b>② 落到人和数字</b>（谁出钱、谁拍板、差多少、几月能走）；<b>③ 给一个他今天就能做的小动作</b>。48 个成交会话、5376 条客户消息里，客户递顾虑 123 次，老师下两句还在追问的只有 7 次，其余都在安慰、转产品、报价。</p>

  <article class="q" data-no="Q51" data-tag="②动机与顾虑" data-lv="中">
    <div class="qh"><b class="no">Q51</b><span class="chip t2">② 动机与顾虑</span><span class="lv">中</span>
      <label class="pick"><input type="checkbox"><span>选中</span></label></div>
    <div class="qb">
      <p class="stem">客户看完价目表，回你一句：「我觉得咱们价格太贵了。」要求两句以内接住：不许讲课程包含什么、不许提优惠，并且让客户自己报出一个数字。再写一句——为什么「太贵了」这句话本身不提供任何信息。</p>
      <details><summary>参考答案与评分点</summary>
        <div class="ans"><span class="key">见下</span>
          <p><b>参考：</b>「你现在是拿哪家在比？——你心里给这件事留的预算大概多少？」</p>
          <p><b>为什么这句不提供信息：</b>「贵」是比出来的，不比不知道在跟谁比。客户心里的对标可能是隔壁机构、可能是他一个月工资、也可能是朋友说的「几千块就能学」。不问出这个锚点，你讲的每一句价值都在跟一个你不知道的数字打架。</p>
          <p><b>真实来回：</b>客户说「我觉得咱们价格太贵了」，老师问「咱的预算是多少呀」，客户回「乐刻的是5000的」。到这一句，你才知道差的是 17000 还是 500——该讲分期、讲回报还是讲班期，全看这个数。</p>
          <p><b>必须写到：</b>① 不解释、不降价；② 问出对标机构或预算数字；③ 说清「贵」是相对锚点。</p>
          <span class="warn">扣分点：回「我们这个包含教材和考证，还送三个月住宿」——客户说的是贵，你答的是值，两条线没交叉。</span>
        </div>
      </details>
    </div>
  </article>

  <article class="q" data-no="Q52" data-tag="②动机与顾虑" data-lv="难">
    <div class="qh"><b class="no">Q52</b><span class="chip t2">② 动机与顾虑</span><span class="lv h">难</span>
      <label class="pick"><input type="checkbox"><span>选中</span></label></div>
    <div class="qb">
      <p class="stem">客户连着两周都说「在跟家里商量」，你每次都回「好的，商量好跟我说」。写出你下一次要发的三句：一句问出谁在拍板，一句问出他们到底担心什么，一句让家里那位不用靠客户转述就能听到你说的话。再补一问：客户说「他说他怕我被骗」，这一句你怎么拆？</p>
      <details><summary>参考答案与评分点</summary>
        <div class="ans"><span class="key">见下</span>
          <p><b>三句：</b></p>
          <div class="sam">「家里主要是谁跟你一起拿主意？」<br>
          「他担心的是钱这块，还是怕这事不靠谱？」<br>
          「要不你把他拉进来，我把课表、住宿、退费和就业推荐一次讲清楚，省得你回去转述。」</div>
          <p><b>怎么拆「怕被骗」：</b>「不放心你来学，还是不放心交这个钱？」——真实会话里老师就是这么问的，客户立刻答「交钱」「他说他怕我被骗」。问题从「家里不同意」缩成「怎么让付款这件事可验证」：对公账户、合同条款、开班前可退、校区实拍，一样一样摆出来。</p>
          <p><b>必须写到：</b>① 决策人（谁拍板、谁出钱）；② 担心的具体那一块（学 / 钱 / 前途）；③ 让决策人直接接触信息，而不是让客户当传声筒。</p>
          <span class="warn">「跟家里商量」不是托词，是客户已经替你说了话、但没说服对方。你继续等，等于让他一个人去打这场仗。</span>
        </div>
      </details>
    </div>
  </article>

  <article class="q" data-no="Q53" data-tag="②动机与顾虑" data-lv="易">
    <div class="qh"><b class="no">Q53</b><span class="chip t2">② 动机与顾虑</span><span class="lv">易</span>
      <label class="pick"><input type="checkbox"><span>选中</span></label></div>
    <div class="qb">
      <p class="stem">客户连着发两条：「商量的差不多了」「定金是怎么交呢」。你上一句刚发的是「咱后来还是选 25 号的班嘛」。问：这个时候重问班期，错在哪？写出你该发的那一条（两句以内，要含班期、金额、可退、收款动作）。</p>
      <details><summary>参考答案与评分点</summary>
        <div class="ans"><span class="key">见下</span>
          <p><b>错在哪：</b>客户已经在问付款路径，说明班期这关他自己过了。你重问一遍，他会觉得刚才那句没被听见——刚热起来的那一下，当场掉一档。</p>
          <p><b>该发的那条：</b>「25 号这期我先给你占上，定金 500 从学费里扣、开班前有事可退，你把姓名和电话发我，我生成收款码给你。」</p>
          <p><b>真实教训：</b>客户说「商量的差不多了」，紧接着问「定金是怎么交呢」，老师下一句还在确认「咱后来还是选 25 号的班嘛」。客户在问「怎么付」，老师在问「你要不要」，两句话没接上。</p>
          <p><b>必须写到：</b>① 指出「问定金」就是决定已经做了；② 下一句要同时给到班期、金额、退款规则、收款动作里至少三项；③ 不再重复已经确认过的信息。</p>
          <span class="warn">这一题最容易被跳过，因为看起来「太简单」。但库里大量单子就是在这里多绕了一圈，热度一过，客户就去问下一家了。</span>
        </div>
      </details>
    </div>
  </article>

  <article class="q" data-no="Q54" data-tag="②动机与顾虑" data-lv="中">
    <div class="qh"><b class="no">Q54</b><span class="chip t2">② 动机与顾虑</span><span class="lv">中</span>
      <label class="pick"><input type="checkbox"><span>选中</span></label></div>
    <div class="qb">
      <p class="stem">客户：「学费我拿得出，但吃住这三个月就没了。」写你要确认的两个数字、一个日期，并说明确认完之后你手上多了一个什么选择。</p>
      <details><summary>参考答案与评分点</summary>
        <div class="ans"><span class="key">见下</span>
          <p><b>两个数字：</b>学费之外他手上还剩多少（能撑几个月吃住）；每月固定支出多少（房租、家用、还款）。</p>
          <p><b>一个日期：</b>几月能凑齐、几月发工资、几月能离职——落到月，不落到「以后」。</p>
          <p><b>多出来的选择：</b>缺口在生活费，不在学费。那就不是降价问题，而是分期、延到下一期、先交定金锁价这三条路——每一条都能给，且都不动学费。</p>
          <p><b>真实来回：</b>客户后面自己说了「2万一个人，最多预算了，吃住还要花钱」。这个「2 万」才是你能用的数，前面所有「理解你的难处」都不如它有用。</p>
          <p><b>必须写到：</b>数字要落到客户自己报的额度，不能写「了解他的经济情况」；日期要具体到月；结论要指出缺口在生活费。</p>
          <span class="warn">扣分点：回「咱们可以先交定金，剩下的分期」。客户还没报数字，你就先给方案——他只会觉得你在急着收钱。</span>
        </div>
      </details>
    </div>
  </article>

  <article class="q" data-no="Q55" data-tag="②动机与顾虑" data-lv="中">
    <div class="qh"><b class="no">Q55</b><span class="chip t2">② 动机与顾虑</span><span class="lv">中</span>
      <label class="pick"><input type="checkbox"><span>选中</span></label></div>
    <div class="qb">
      <p class="stem">客户：「我怕我跟不上。」写出三句：一句把「跟不上」拆成一个具体环节，一句给一个他今天就能做完的验证动作，一句说明你为什么不能承诺「包学会」。</p>
      <details><summary>参考答案与评分点</summary>
        <div class="ans"><span class="key">见下</span>
          <p><b>参考：</b></p>
          <div class="sam">拆：「你怕的是理论背不下来，还是动作怎么练都练不对？」<br>
          验证：「理论这块我把第一阶段资料先发你，你今晚看一章，看不看得进去自己就有数；动作这块你来上一节体验课，教练当场告诉你现在差在哪。」<br>
          不承诺：「我说包你会，你也不会信。能保证的是每个动作教练逐个看、每周有考核，掉队了班主任会找你——这是流程，不是口号。」</div>
          <p><b>必须写到：</b>① 拆到具体环节（理论 / 动作 / 坚持）；② 验证动作今天能做、成本接近零；③ 明确不承诺「包学会」，换成可检查的流程。</p>
          <span class="warn">「怕跟不上」是三层混在一起：怕记不住、怕学不会动作、怕自己坚持不住。你回「不用担心，都能学会」，三层一层都没碰到。</span>
        </div>
      </details>
    </div>
  </article>

  <article class="q" data-no="Q56" data-tag="②动机与顾虑" data-lv="难">
    <div class="qh"><b class="no">Q56</b><span class="chip t2">② 动机与顾虑</span><span class="lv h">难</span>
      <label class="pick"><input type="checkbox"><span>选中</span></label></div>
    <div class="qb">
      <p class="stem">客户：「你们包分配吗？」写出你的接法（三句以内），要求既不答「包」也不答「不包」，并且给一个他能自己去核实的凭据。</p>
      <details><summary>参考答案与评分点</summary>
        <div class="ans"><span class="key">见下</span>
          <p><b>参考：</b></p>
          <div class="sam">「你问包分配，是希望学完直接有地方去，还是怕学完没人要？」<br>
          「我们是推荐就业——按你想去的城市、证书、体型推，一线和体德学生多的城市优先，毕业之后第 1、3、6 个月各回访一次。」<br>
          「合作单位和往届学生去向我直接发你，你自己看是不是你想去的那些店。」</div>
          <p><b>为什么不能直接答：</b>答「包」是给自己挖坑——真到毕业推的店不对口，前面攒的信任一次清零；答「不包」又等于把客户推给下一家。他问的其实不是这个词，是「学完到底谁管我」。</p>
          <p><b>真实来回：</b>客户问「还包分配？」，老师只回了一句「毕业以后就业这块是我们给你推荐好哦」，客户接着就问别的了——词换了，疑没解。</p>
          <p><b>必须写到：</b>① 先分清他怕的是「没地方去」还是「推的地方不对口」；② 说清推荐机制（城市 / 证书 / 回访）；③ 给可核实凭据（名单、去向、回访记录）。</p>
          <span class="warn">这题和 Q54 是一对：一个问钱够不够，一个问学完有没有人要。两个都答成「我们很好」，客户就走了。</span>
        </div>
      </details>
    </div>
  </article>
''' + E + "\n\n  "

s = io.open(P, encoding="utf-8").read()

# 1) 摘旧块
if B in s:
    a = s.index(B)
    b = s.index(E, a) + len(E)
    for tail in ("\n\n  ", "\n\n", "\n"):
        if s.startswith(tail, b):
            b += len(tail)
            break
    s = s[:a] + s[b:]

# 2) 场景判级：标题归到「六」，题号按顺序排 57 起
m = re.search(r'<h2 class="sec">[五六]、场景判级 5 题', s)
assert m, "找不到场景判级标题"
if "五、" in m.group(0):
    s = s[:m.start()] + m.group(0).replace("五、", "六、") + s[m.end():]
    m = re.search(r'<h2 class="sec">六、场景判级 5 题', s)

tail = s[m.end():]
arts = list(re.finditer(r'<article class="q" data-no="Q\d+"[^>]*>.*?</article>', tail, re.S))
assert len(arts) == 5, "场景题数量不是 5：%d" % len(arts)

parts, last = [], 0
for i, art in enumerate(arts):
    no = "Q%02d" % (57 + i)
    blk = art.group(0)
    blk = re.sub(r'data-no="Q\d+"', 'data-no="%s"' % no, blk, count=1)
    blk = re.sub(r'<b class="no">Q\d+</b>', '<b class="no">%s</b>' % no, blk, count=1)
    parts.append(tail[last:art.start()])
    parts.append(blk)
    last = art.end()
parts.append(tail[last:])
s = s[:m.end()] + "".join(parts)

# 3) 插新块到场景判级标题前
pos = s.index('<h2 class="sec">六、场景判级 5 题')
s = s[:pos] + BLOCK + s[pos:]

# 4) 计数与说明同步（幂等：已是新值就跳过）
reps = [
    ("（55 题，选题用）", "（61 题，选题用）"),
    ("<h1>55 道题，按编号挑</h1>", "<h1>61 道题，按编号挑</h1>"),
    ("单选 16、多选 8、判断 10、主观 16、场景判级 5。",
     "单选 16、多选 8、判断 10、主观 16、顾虑接住 6、场景判级 5。"),
    ("<div><b>55</b>题</div>", "<div><b>61</b>题</div>"),
    ("Q50 的四问全但未成交样本取自另一组执勤客户。</p>",
     "Q50 的四问全但未成交样本取自另一组执勤客户。Q51–Q56 是顾虑接住专项，客户原话逐条取自已成交会话：「乐刻的是5000的」「他说他怕我被骗」「商量的差不多了」「定金是怎么交呢」「2万一个人，最多预算了，吃住还要花钱」「我怕我跟不上」「还包分配？」；老师那几句没接住的回应同样是原话。</p>"),
]
for old, rep in reps:
    if old in s:
        s = s.replace(old, rep, 1)

io.open(P, "w", encoding="utf-8", newline="").write(s)

print("写入完成：%d 字符" % len(s))
print("md5:", hashlib.md5(s.encode("utf-8")).hexdigest())
nos = re.findall(r'data-no="(Q\d+)"', s)
print("题目数：%d" % len(nos), "重复：", [x for x in set(nos) if nos.count(x) > 1] or "无")
