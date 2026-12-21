# Homelab

k3s を中心とした個人用インフラの構成管理プロジェクト。

## 目的

- 構成変更を Git で追跡し、レビュー・検証・復旧を可能にする。
- 公開可能な汎用構成と、実環境固有の設定を分離する。
- 将来的に GitOps と Infrastructure as Code を段階的に導入する。

これは初期テンプレートであり、稼働中の環境を記録したものではない。

## 構成

```text
.github/                 GitHub Actions、Issue・PR テンプレート
ansible/                 汎用ロールの将来の配置場所
docs/                    設計・運用・初期 Issue 案
kubernetes/
  clusters/example/      公開可能な検証用 Kustomize 入口
  infrastructure/        基盤コンポーネント（初期は空）
  applications/          アプリケーション（初期は空）
scripts/                 公開前の検査
tests/                   検査スクリプトのテスト
```

## 設計と運用

- [設計原則](docs/design-principles.md)
- [公開範囲・秘密情報](docs/publication-policy.md)
- [運用と復旧の方針](docs/operations.md)
- [ADR 0001: 公開構成と実環境の分離](docs/adr/0001-public-private-boundary.md)
- [初期 Issue 案](docs/initial-issues.md)
- [セキュリティ報告](SECURITY.md)

## ローカルで検証する

Git、Python 3.10 以上、Kustomize 対応の kubectl、Gitleaks CLI を用意する。
k3s ノードでは kubectl の代わりに `sudo k3s kubectl` を利用できる（必要な場合）。

```sh
# 初回のみ：まだ Git 管理されていない場合
git init -b main

# 変更をステージする前に内容を目視確認する
git status --short
git add README.md SECURITY.md .gitignore .github docs kubernetes ansible scripts tests

# ステージ済み構成を検査する
python3 -m unittest discover -s tests -v
python3 scripts/check-public.py
gitleaks git --pre-commit --staged --redact .
kubectl kustomize kubernetes/clusters/example

# 最初のコミット後、公開前に全ローカル参照の履歴も検査する
git commit -m "chore: initialize homelab"
gitleaks git --log-opts="--all" --redact .
```

初期構成のレンダリング結果は検証用 Namespace 1 件のみ。クラスタには何も適用しない。
公開前のレビューと検査を別途実施すること。CI はデプロイを行わない。

既存環境への適用は対象コンテキスト、差分、アクセス権限、復旧手順を確認してから個別に行う。

## License

This project is licensed under the MIT License.
See [LICENSE](LICENSE) for details.

## 参考

- [K3s](https://docs.k3s.io/)
- [Kustomize](https://kubernetes.io/docs/tasks/manage-kubernetes-objects/kustomization/)
- [Gitleaks](https://github.com/gitleaks/gitleaks)
