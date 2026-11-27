import{an as a,o as e,c as n,ao as l}from"./app-35e1bcb3.js";const t={class:"prose prose-sm m-auto text-left"},o=l(`<h1>HTML 页面管理 &amp; 查看功能流程</h1><h2>文件结构</h2><pre hidden></pre><div class="shiki-container language-"><pre class="shiki shiki-dark vitesse-dark" style="background-color:#121212;" tabindex="0"><code><span class="line"><span style="color:#dbd7caee;">src/layouts/blank.vue                              # 空白布局（查看页使用）</span></span>
<span class="line"><span style="color:#dbd7caee;">src/pages/htmlView/index.vue                       # 管理页面</span></span>
<span class="line"><span style="color:#dbd7caee;">src/pages/htmlPageViewer/index.vue                 # 查看页面（中转页）</span></span>
<span class="line"><span style="color:#dbd7caee;">src/pages/htmlPageViewer/components/LoginDialog.vue # 登录弹窗</span></span>
<span class="line"><span style="color:#dbd7caee;">src/pages/htmlPageViewer/components/CaptchaInput.vue # 验证码组件（Canvas）</span></span>
<span class="line"><span style="color:#dbd7caee;">src/modules/permission.ts                          # 路由守卫（htmlPageViewer 白名单）</span></span>
<span class="line"><span style="color:#dbd7caee;">src/utils/request.ts                               # Axios 拦截器（400 正常返回）</span></span>
<span class="line"><span style="color:#dbd7caee;"></span></span></code></pre><pre class="shiki shiki-light vitesse-light" style="background-color:#ffffff;" tabindex="0"><code><span class="line"><span style="color:#393a34;">src/layouts/blank.vue                              # 空白布局（查看页使用）</span></span>
<span class="line"><span style="color:#393a34;">src/pages/htmlView/index.vue                       # 管理页面</span></span>
<span class="line"><span style="color:#393a34;">src/pages/htmlPageViewer/index.vue                 # 查看页面（中转页）</span></span>
<span class="line"><span style="color:#393a34;">src/pages/htmlPageViewer/components/LoginDialog.vue # 登录弹窗</span></span>
<span class="line"><span style="color:#393a34;">src/pages/htmlPageViewer/components/CaptchaInput.vue # 验证码组件（Canvas）</span></span>
<span class="line"><span style="color:#393a34;">src/modules/permission.ts                          # 路由守卫（htmlPageViewer 白名单）</span></span>
<span class="line"><span style="color:#393a34;">src/utils/request.ts                               # Axios 拦截器（400 正常返回）</span></span>
<span class="line"><span style="color:#393a34;"></span></span></code></pre></div><h2>一、管理页面 /htmlView</h2><p>使用 <code>default</code> 布局（有头部侧栏），登录后访问。</p><h3>功能</h3><ol><li><p><strong>上传 HTML 文件</strong></p><ul><li>拖拽或点击上传 <code>.html/.htm</code> 文件</li><li>自动重命名为 <code>page+时间戳.html</code></li><li>上传成功后自动填充页面地址</li></ul></li><li><p><strong>新增页面</strong></p><ul><li>填写页面名称、选择可见范围、提交保存</li><li>可见范围：0-对外公开、1-内部公开（默认）、2-同组可见、3-仅自己可见</li></ul></li><li><p><strong>页面列表</strong></p><ul><li>按名称、时间范围筛选</li><li>显示：页面名称、页面地址（点击复制）、可见范围（Tag）、上传时间</li><li>操作：预览（新标签打开）、删除</li></ul></li></ol><h3>接口</h3><table><thead><tr><th>功能</th><th>方法</th><th>路径</th><th>参数</th></tr></thead><tbody><tr><td>上传</td><td>POST</td><td><code>/admin/databoard.htmlfile/uploadHtml</code></td><td>FormData: <code>data_html</code>，header 带 token</td></tr><tr><td>列表</td><td>GET</td><td><code>/admin/databoard.htmlfile/getHtmlList</code></td><td><code>page</code>, <code>pagenum</code>, <code>name</code>, <code>start_time</code>, <code>end_time</code></td></tr><tr><td>保存</td><td>POST</td><td><code>/admin/databoard.htmlfile/saveFile</code></td><td><code>file_name</code>, <code>file_url</code>, <code>privacy_type</code></td></tr><tr><td>删除</td><td>POST</td><td><code>/admin/databoard.htmlfile/deleteFile</code></td><td><code>id</code></td></tr></tbody></table><p>列表返回字段：<code>id</code>, <code>name</code>, <code>file_url</code>, <code>privacy_type</code>, <code>created_at</code></p><h2>二、查看页面 /htmlPageViewer?id=xxx</h2><p>使用 <code>blank</code> 布局（无头部侧栏），全屏 iframe 展示。<strong>已加入路由白名单，无需登录即可进入页面。</strong></p><h3>流程</h3><pre hidden></pre><div class="shiki-container language-"><pre class="shiki shiki-dark vitesse-dark" style="background-color:#121212;" tabindex="0"><code><span class="line"><span style="color:#dbd7caee;">用户访问 /htmlPageViewer?id=xxx</span></span>
<span class="line"><span style="color:#dbd7caee;">  │</span></span>
<span class="line"><span style="color:#dbd7caee;">  ├─ 缺少 id 参数 → 显示错误提示</span></span>
<span class="line"><span style="color:#dbd7caee;">  │</span></span>
<span class="line"><span style="color:#dbd7caee;">  └─ 调用 getFileUrl 接口</span></span>
<span class="line"><span style="color:#dbd7caee;">       │</span></span>
<span class="line"><span style="color:#dbd7caee;">       ├─ code=200 → 拿到 file_url → 全屏 iframe 展示</span></span>
<span class="line"><span style="color:#dbd7caee;">       │              （公开页面直接到这一步）</span></span>
<span class="line"><span style="color:#dbd7caee;">       │</span></span>
<span class="line"><span style="color:#dbd7caee;">       ├─ code=400 → 弹出登录弹窗</span></span>
<span class="line"><span style="color:#dbd7caee;">       │              │</span></span>
<span class="line"><span style="color:#dbd7caee;">       │              ├─ 用户输入 账号 + 密码 + 验证码</span></span>
<span class="line"><span style="color:#dbd7caee;">       │              ├─ 调用登录接口 → 成功拿到 token</span></span>
<span class="line"><span style="color:#dbd7caee;">       │              └─ 自动再次调用 getFileUrl → 展示页面</span></span>
<span class="line"><span style="color:#dbd7caee;">       │</span></span>
<span class="line"><span style="color:#dbd7caee;">       └─ 其他错误 → 显示错误信息</span></span>
<span class="line"><span style="color:#dbd7caee;"></span></span></code></pre><pre class="shiki shiki-light vitesse-light" style="background-color:#ffffff;" tabindex="0"><code><span class="line"><span style="color:#393a34;">用户访问 /htmlPageViewer?id=xxx</span></span>
<span class="line"><span style="color:#393a34;">  │</span></span>
<span class="line"><span style="color:#393a34;">  ├─ 缺少 id 参数 → 显示错误提示</span></span>
<span class="line"><span style="color:#393a34;">  │</span></span>
<span class="line"><span style="color:#393a34;">  └─ 调用 getFileUrl 接口</span></span>
<span class="line"><span style="color:#393a34;">       │</span></span>
<span class="line"><span style="color:#393a34;">       ├─ code=200 → 拿到 file_url → 全屏 iframe 展示</span></span>
<span class="line"><span style="color:#393a34;">       │              （公开页面直接到这一步）</span></span>
<span class="line"><span style="color:#393a34;">       │</span></span>
<span class="line"><span style="color:#393a34;">       ├─ code=400 → 弹出登录弹窗</span></span>
<span class="line"><span style="color:#393a34;">       │              │</span></span>
<span class="line"><span style="color:#393a34;">       │              ├─ 用户输入 账号 + 密码 + 验证码</span></span>
<span class="line"><span style="color:#393a34;">       │              ├─ 调用登录接口 → 成功拿到 token</span></span>
<span class="line"><span style="color:#393a34;">       │              └─ 自动再次调用 getFileUrl → 展示页面</span></span>
<span class="line"><span style="color:#393a34;">       │</span></span>
<span class="line"><span style="color:#393a34;">       └─ 其他错误 → 显示错误信息</span></span>
<span class="line"><span style="color:#393a34;"></span></span></code></pre></div><h3>接口</h3><table><thead><tr><th>功能</th><th>方法</th><th>路径</th><th>参数</th><th>返回</th></tr></thead><tbody><tr><td>获取资源地址</td><td>GET</td><td><code>/admin/databoard.htmlfile/getFileUrl</code></td><td><code>id</code></td><td>code=200: <code>{ file_url, privacy_type }</code> / code=400: <code>{ msg: &quot;需要登录后访问&quot; }</code></td></tr><tr><td>登录</td><td>POST</td><td><code>/admin/databoard.login/index</code></td><td><code>username</code>, <code>password</code></td><td>code=200: <code>{ token }</code></td></tr></tbody></table><h3>关键实现细节</h3><ul><li><strong>路由白名单</strong>：<code>permission.ts</code> 中 <code>whiteList</code> 包含 <code>/htmlPageViewer</code>，未登录不跳转 SSO</li><li><strong>400 不弹通知</strong>：<code>request.ts</code> 拦截器中 code=400 正常返回数据，不 ElNotification，由组件处理</li><li><strong>验证码</strong>：CaptchaInput 组件，Canvas 绘制 4 位随机字符（排除 I/O/0/1），噪点 + 干扰线 + 旋转，点击刷新，大小写不敏感</li><li><strong>登录弹窗</strong>：不可关闭（无关闭按钮、不可点遮罩关闭），登录按钮有 loading 状态，验证码错误自动刷新</li><li><strong>登录成功后</strong>：清除旧的 error/url 状态 → 重新调 getFileUrl</li></ul>`,20),c=[o],m=[],y={__name:"FLOW",setup(d,{expose:s}){return s({frontmatter:{meta:[]}}),a({meta:[]}),(r,h)=>(e(),n("div",t,c))}};export{y as default,m as meta};
