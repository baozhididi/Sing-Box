# 更新日志

## 1.0.1

- 首个版本：Sing-Box 原生 FPK（x86 / arm），内核 sing-box 1.14.11
- 管理页：配置编辑 / 校验 / 备份恢复 / 重载；订阅列表勾选、编辑、删除；订阅导入（sing-box / Clash / base64 / 节点链接）
- 内置官方 Web 控制面板（dashboard 原样打包），右下角悬浮「配置」按钮返回管理页
- 默认端口 SOCKS 52333 / 混合 52334 / 面板 52778，向导可改
- 应用包名统一为 `singbox`（入口 `/app/singbox`，数据目录 `/vol1/@appdata/singbox`）
- 首次打开提示面板访问说明（手机 App 中继模式不可访问，建议 Cloudflare Tunnel 反代），设置页「关于」提供完整步骤
- 补齐 `wizard/config`：安装后可在应用设置「配置」里修改 SOCKS / 混合 / 面板端口
