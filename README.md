# Microsoft 分流规则

目标是让 OneDrive 文件同步、系统更新和应用下载尽量直连。按域名匹配，不检测文件大小，也不解密 HTTPS。

## 选择规则

按表中顺序放在地区判断和兜底规则之前。只需省流量时可跳过第一行。规则文件不包含策略名。

| 规则 | 建议 | 范围 |
| --- | --- | --- |
| OneDrive-Web | 网页直连失败时才用代理 | 仅精确匹配 onedrive.live.com，须放在 Storage 前面 |
| OneDrive-Storage | DIRECT | 个人版文件、同步、分享和相关服务，含网页入口的子域名 |
| SharePoint | DIRECT | 企业网盘和站点，会影响 SharePoint 网页 |
| Microsoft-Update | DIRECT | Windows 更新和微软下载 |
| Microsoft-Store | DIRECT | 应用分发和传递优化，可能与更新共用 |
| Microsoft-Login | 按需直连 | 常见登录入口 |
| Microsoft-Office | 按需选择 | Office 应用与安装资源 |
| Microsoft-Copilot | 按需选择 | 常见网页入口 |

若数据也通过网页入口传输，该部分遵循网页策略。未收录的域名按其他规则处理。直连失败时 DIRECT 本身不会切换至代理。避免把共享 CDN、微软全域或整个 IP 段统一分流。

## Mihomo

使用 rule/Mihomo 下的 classical YAML。把 PROXY 替换为已有策略名。下例只演示两个规则集，需合并到现有配置中。

```yaml
rule-providers:
  od-web:
    type: http
    behavior: classical
    url: https://raw.githubusercontent.com/pigxyz/microsoft-rules/main/rule/Mihomo/OneDrive-Web.yaml
    path: ./ruleset/od-web.yaml
    interval: 86400
  od-storage:
    type: http
    behavior: classical
    url: https://raw.githubusercontent.com/pigxyz/microsoft-rules/main/rule/Mihomo/OneDrive-Storage.yaml
    path: ./ruleset/od-storage.yaml
    interval: 86400
rules:
  - RULE-SET,od-web,PROXY
  - RULE-SET,od-storage,DIRECT
```

## Surge / Shadowrocket

```ini
[Rule]
RULE-SET,https://raw.githubusercontent.com/pigxyz/microsoft-rules/main/rule/Surge/OneDrive-Web.list,PROXY
RULE-SET,https://raw.githubusercontent.com/pigxyz/microsoft-rules/main/rule/Surge/OneDrive-Storage.list,DIRECT
```

## 维护

domains.txt 按组记录域名，等号表示精确匹配，其余按后缀匹配。人工复核域名后运行 python3 build.py 生成文件，再运行 python3 build.py --check 检查文件和边界用例。客户端定期拉取只获取已发布的版本。

参考 [微软个人版端点](https://learn.microsoft.com/en-us/sharepoint/required-urls-and-ports)、[Microsoft 365 端点](https://learn.microsoft.com/en-us/microsoft-365/enterprise/urls-and-ip-address-ranges)、[v2fly 分类](https://github.com/v2fly/domain-list-community/blob/master/data/onedrive) 和 [blackmatrix7 分类](https://github.com/blackmatrix7/ios_rule_script/tree/master/rule/Surge/OneDrive)。端点清单用于识别服务，线路建议由本项目制定。此处仅收录选定域名，不能用作完整的防火墙白名单。
