# Day 26: システムパフォーマンス最適化とユーザー管理機能強化

## 今日のゴール

アプリケーションのパフォーマンスを向上させ、より高度なユーザー管理機能（プロファイル編集、通知設定、アクティビティ履歴等）を実装します。実用的なプロダクションレベルの機能を追加して、システム全体の完成度を高めます。

## なぜこれを学ぶのか？

現代の Web アプリケーションでは、基本機能だけでなく、ユーザビリティや管理機能の充実が重要です。ユーザーが自分のプロファイルを管理し、通知設定をカスタマイズできることで、より使いやすいシステムになります。また、システムのパフォーマンス最適化により、ユーザー体験が大幅に改善されます。

## 実装内容

### 1. ユーザーモデルの拡張

まず、ユーザーモデルにプロファイル機能と通知設定を追加します。

```python
# app/models/user.py
class User(UserMixin, db.Model):
    # 既存フィールド...

    # プロファイル関連
    profile_bio: Mapped[Optional[str]] = mapped_column(db.Text, nullable=True)
    profile_skills: Mapped[Optional[str]] = mapped_column(db.Text, nullable=True)
    profile_avatar_filename: Mapped[Optional[str]] = mapped_column(db.String(255), nullable=True)
    last_login_at: Mapped[Optional[datetime]] = mapped_column(db.DateTime, nullable=True)
    login_count: Mapped[int] = mapped_column(db.Integer, default=0)

    # 通知設定
    email_notifications: Mapped[bool] = mapped_column(db.Boolean, default=True)
    task_notifications: Mapped[bool] = mapped_column(db.Boolean, default=True)
    comment_notifications: Mapped[bool] = mapped_column(db.Boolean, default=True)
```

これらのフィールドにより、以下の機能が可能になります：

- **プロファイル情報**: 自己紹介、スキル、アバター画像の管理
- **ログイン履歴**: 最終ログイン日時、ログイン回数の追跡
- **通知設定**: 各種通知の有効/無効をユーザーが制御

### 2. プロファイル管理フォーム

ユーザーが自分のプロファイルを編集するためのフォームを作成します。

```python
# app/forms/profile.py
class UserProfileForm(FlaskForm):
    display_name = StringField('表示名', validators=[Optional(), Length(max=120)])
    email = StringField('メールアドレス', validators=[DataRequired(), Email()])
    department = StringField('部署', validators=[Optional(), Length(max=120)])
    profile_bio = TextAreaField('自己紹介', validators=[Optional(), Length(max=500)])
    profile_skills = StringField('スキル', validators=[Optional(), Length(max=200)])
    profile_avatar = FileField('アバター画像', validators=[
        FileAllowed(['jpg', 'png', 'gif'], 'JPG, PNG, GIF形式のみ対応')
    ])
    # 通知設定
    email_notifications = BooleanField('メール通知を受け取る', default=True)
    task_notifications = BooleanField('タスク関連通知を受け取る', default=True)
    comment_notifications = BooleanField('コメント通知を受け取る', default=True)
```

### 3. プロファイル機能のルート

プロファイル表示・編集・設定管理のルートを実装します。

```python
# app/routes/profile.py
@profile_bp.route('/')
@login_required
def index():
    """プロファイル表示"""
    return render_template('profile/index.html', user=current_user)

@profile_bp.route('/edit', methods=['GET', 'POST'])
@login_required
def edit():
    """プロファイル編集"""
    form = UserProfileForm()

    if form.validate_on_submit():
        # プロファイル情報更新
        current_user.display_name = form.display_name.data
        current_user.email = form.email.data
        # アバター画像の保存処理
        # 通知設定の更新
        db.session.commit()
        flash('プロファイルを更新しました', 'success')
```

### 4. プロファイル表示テンプレート

ユーザーのプロファイル情報を美しく表示するテンプレートを作成します。

```html
<!-- app/templates/profile/index.html -->
<div class="container mt-4">
  <div class="row">
    <div class="col-lg-4">
      <!-- プロファイルカード -->
      <div class="card shadow-sm mb-4">
        <div class="card-body text-center">
          <!-- アバター表示 -->
          <div class="mb-3">
            {% if user.profile_avatar_filename %}
            <img
              src="{{ url_for('static', filename='uploads/avatars/' + user.profile_avatar_filename) }}"
              alt="Avatar"
              class="rounded-circle"
              width="120"
              height="120"
            />
            {% else %}
            <div
              class="rounded-circle bg-{{ user.avatar_color }} text-white"
              style="width: 120px; height: 120px;"
            >
              {{ user.name[0].upper() }}
            </div>
            {% endif %}
          </div>
          <!-- ユーザー情報表示 -->
        </div>
      </div>
    </div>
  </div>
</div>
```

### 5. パフォーマンス最適化機能

ログイン情報の自動更新機能を実装します。

```python
# app/__init__.py
@login_manager.user_loader
def load_user(user_id):
    user = User.query.get(int(user_id))
    if user:
        # ログイン時に情報を自動更新
        user.update_login_info()
        db.session.commit()
    return user
```

## ポイント解説

### 1. プロファイル機能の重要性

**プロファイル機能**は、ユーザーがシステムに愛着を持つための重要な要素です。これは、SNS で自分のプロフィール写真を設定するのと同じ心理効果があります。

- **個人化**: システムを「自分のもの」として感じられる
- **識別性**: 他のユーザーからの認識が向上
- **モチベーション**: 完成度の高いプロファイルを作ることが動機になる

### 2. 通知設定のユーザビリティ

**通知設定**は、ユーザーが自分に最適な使い方を選択できるようにする機能です。

例えば、レストランで「辛さを選択できる」のと同じように、ユーザーは自分の作業スタイルに合わせて通知レベルを調整できます：

- **集中タイプ**: 重要な通知のみ受信
- **コミュニケーション重視**: すべての通知を受信
- **メール嫌い**: ブラウザ内通知のみ

### 3. アバター画像とファイル管理

**アバター画像機能**では、以下の技術的ポイントを学習できます：

- **ファイルアップロード**: Flask-WTF を使った安全なファイル処理
- **ファイル保存**: セキュアなファイル名生成と保存場所の管理
- **画像表示**: 静的ファイルとしての画像配信

これは、EC サイトで商品画像をアップロードする機能と本質的に同じ仕組みです。

### 4. ログイン履歴の追跡

**ログイン履歴**は、システムの利用状況を把握するための重要な指標です：

- **セキュリティ**: 不正アクセスの検知
- **ユーザー行動分析**: システムの使用パターン把握
- **エンゲージメント**: ユーザーのアクティブ度測定

## 今日の成果

プロファイル機能により、以下のことが可能になります：

1. **個人情報管理**: ユーザーが自分の情報を自由に編集
2. **通知カスタマイズ**: 各ユーザーの好みに応じた通知設定
3. **アバター管理**: 視覚的な個人識別の向上
4. **アクティビティ追跡**: ユーザーの行動履歴の可視化
5. **セキュリティ強化**: ログイン履歴の監視

動作確認は `task run` でサーバーを起動し、ブラウザで `/profile` にアクセスしてプロファイル機能が表示されることを確認してください。

## まとめ

- ユーザーモデルを拡張して、プロファイル情報と通知設定を追加しました
- プロファイル編集機能により、ユーザーが自分の情報を管理できるようになりました
- アバター画像機能により、システムの個人化が可能になりました
- ログイン履歴の追跡により、セキュリティとユーザー行動分析が強化されました

## 更新履歴

- Day 26: 初版作成
