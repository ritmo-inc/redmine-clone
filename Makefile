.PHONY: zip-export zip-list zip-clean

SCAFFOLD_DIR := build/scaffold

# 販売用 ZIP 作成。中身は Day0 の scaffold（scripts/build-scaffold.sh が
# material/_meta/scaffold-manifest.json から作る）だけで、完成品の app/ と tests/ は入らない。
# 下の -x は manifest の「除外」と「untracked」を zip の書式にしたもの。scaffold には元から入らないが、
# build-scaffold.sh が誤って写したときの二重の止めとして置く。manifest との食い違いは
# scripts/curriculum-qa/check_scaffold_zip_sync.py が検査するので、片方だけを変えない。
# 最後の verify-zip は、できた ZIP を manifest から作った Day0 のツリーと1バイトずつ比べ、違えば ZIP を消す。
# レシピの書き方が崩れて完成品が入っても、その ZIP が dist/ に残らないようにするため。
zip-export:
	bash scripts/build-scaffold.sh $(SCAFFOLD_DIR)
	mkdir -p dist
	rm -f dist/redmine-clone.zip
	cd $(SCAFFOLD_DIR) && TZ=UTC zip -r -X -q ../../dist/redmine-clone.zip . \
		-x ".markdownlint.json" \
		-x ".node-version" \
		-x ".textlintrc.json" \
		-x ".tool-versions" \
		-x "AGENTS.md" \
		-x "Makefile" \
		-x "README.md" \
		-x "course-spec.yaml" \
		-x "package-lock.json" \
		-x "package.json" \
		-x "pytest.ini" \
		-x "renovate.json" \
		-x ".agents/*" \
		-x ".claude/*" \
		-x ".devcontainer/*" \
		-x ".gemini/*" \
		-x ".github/*" \
		-x ".vscode/*" \
		-x "docs/*" \
		-x "logs/*" \
		-x "material/*" \
		-x "migrations/*" \
		-x "prompt/*" \
		-x "script/*" \
		-x "scripts/*" \
		-x "tests/*" \
		-x ".venv/*" \
		-x "instance/*" \
		-x "build/*" \
		-x "dist/*" \
		-x "audit/*" \
		-x ".env"
	python3 scripts/curriculum-qa/scaffold_manifest.py verify-zip dist/redmine-clone.zip
	@echo ""
	@echo "============================================"
	@echo "dist/redmine-clone.zip を作成しました"
	@echo "============================================"

# ZIP内容の確認
zip-list:
	@if [ -f dist/redmine-clone.zip ]; then \
		unzip -l dist/redmine-clone.zip; \
	else \
		echo "dist/redmine-clone.zip が見つかりません"; \
		echo "make zip-export を実行してください"; \
	fi

# ZIP削除
zip-clean:
	rm -f dist/redmine-clone.zip
	@echo "dist/redmine-clone.zip を削除しました"
