import wx
import wx.lib.sized_controls as sc

class MasterPasswordDialog(sc.SizedDialog):
    def __init__(self, parent, *args, **kw):
        super(MasterPasswordDialog, self).__init__(parent, *args, **kw)

        self.SetTitle("Enter Master Password")
        pane = self.GetContentsPane()

        pane.Add(wx.StaticText(pane, -1, "Please enter your master password to unlock the database."),
                 "static",
                 proportion=0,
                 flag=wx.ALL,
                 border=5)

        self.password_ctrl = wx.TextCtrl(pane, -1, "", style=wx.TE_PASSWORD)
        self.password_ctrl.SetSizerProps(expand=True)

        self.SetButtonSizer(self.CreateStdDialogButtonSizer(wx.OK | wx.CANCEL))

        self.Fit()
        self.CenterOnParent()

    def get_password(self) -> str:
        return self.password_ctrl.GetValue()

class AddEditEntryDialog(sc.SizedDialog):
    def __init__(self, parent, title="Add/Edit Entry", entry=None, *args, **kw):
        super(AddEditEntryDialog, self).__init__(parent, title=title, *args, **kw)

        pane = self.GetContentsPane()

        # Entry Name
        pane.Add(wx.StaticText(pane, -1, "Name:"), "static", proportion=0, flag=wx.ALL, border=5)
        self.name_ctrl = wx.TextCtrl(pane, -1, "")
        self.name_ctrl.SetSizerProps(expand=True)

        # Username
        pane.Add(wx.StaticText(pane, -1, "Username:"), "static", proportion=0, flag=wx.ALL, border=5)
        self.username_ctrl = wx.TextCtrl(pane, -1, "")
        self.username_ctrl.SetSizerProps(expand=True)

        # Password
        pane.Add(wx.StaticText(pane, -1, "Password:"), "static", proportion=0, flag=wx.ALL, border=5)
        self.password_ctrl = wx.TextCtrl(pane, -1, "", style=wx.TE_PASSWORD)
        self.password_ctrl.SetSizerProps(expand=True)

        # Notes
        pane.Add(wx.StaticText(pane, -1, "Notes:"), "static", proportion=0, flag=wx.ALL, border=5)
        self.notes_ctrl = wx.TextCtrl(pane, -1, "", style=wx.TE_MULTILINE)
        self.notes_ctrl.SetSizerProps(expand=True, proportion=1)

        if entry:
            self.name_ctrl.SetValue(entry.get("name", ""))
            self.username_ctrl.SetValue(entry.get("username", ""))
            self.password_ctrl.SetValue(entry.get("password", ""))
            self.notes_ctrl.SetValue(entry.get("notes", ""))

        self.SetButtonSizer(self.CreateStdDialogButtonSizer(wx.OK | wx.CANCEL))
        self.Fit()
        self.CenterOnParent()

    def get_values(self) -> dict:
        return {
            "name": self.name_ctrl.GetValue(),
            "username": self.username_ctrl.GetValue(),
            "password": self.password_ctrl.GetValue(),
            "notes": self.notes_ctrl.GetValue()
        }

class PasswordGeneratorDialog(sc.SizedDialog):
    def __init__(self, parent, *args, **kw):
        super(PasswordGeneratorDialog, self).__init__(parent, title="Password Generator", *args, **kw)

        pane = self.GetContentsPane()

        # Password Length
        pane.Add(wx.StaticText(pane, -1, "Password Length:"), "static", proportion=0, flag=wx.ALL, border=5)
        self.length_ctrl = wx.SpinCtrl(pane, -1, "16", min=8, max=128)
        self.length_ctrl.SetSizerProps(expand=True)

        # Character Types
        self.include_uppercase_ctrl = wx.CheckBox(pane, -1, "Include Uppercase (A-Z)")
        self.include_uppercase_ctrl.SetValue(True)
        self.include_lowercase_ctrl = wx.CheckBox(pane, -1, "Include Lowercase (a-z)")
        self.include_lowercase_ctrl.SetValue(True)
        self.include_digits_ctrl = wx.CheckBox(pane, -1, "Include Digits (0-9)")
        self.include_digits_ctrl.SetValue(True)
        self.include_symbols_ctrl = wx.CheckBox(pane, -1, "Include Symbols (!@#$%)")
        self.include_symbols_ctrl.SetValue(True)

        # Generated Password
        pane.Add(wx.StaticText(pane, -1, "Generated Password:"), "static", proportion=0, flag=wx.ALL, border=5)
        self.password_ctrl = wx.TextCtrl(pane, -1, "", style=wx.TE_READONLY)
        self.password_ctrl.SetSizerProps(expand=True)

        # Buttons
        self.generate_button = wx.Button(pane, -1, "Generate")
        self.copy_button = wx.Button(pane, -1, "Copy to Clipboard")

        self.Bind(wx.EVT_BUTTON, self.on_generate, self.generate_button)
        self.Bind(wx.EVT_BUTTON, self.on_copy, self.copy_button)

        self.SetButtonSizer(self.CreateStdDialogButtonSizer(wx.CLOSE))
        self.Fit()
        self.CenterOnParent()

    def on_generate(self, event):
        import string
        import secrets

        length = self.length_ctrl.GetValue()
        chars = ""
        if self.include_uppercase_ctrl.IsChecked():
            chars += string.ascii_uppercase
        if self.include_lowercase_ctrl.IsChecked():
            chars += string.ascii_lowercase
        if self.include_digits_ctrl.IsChecked():
            chars += string.digits
        if self.include_symbols_ctrl.IsChecked():
            chars += string.punctuation

        if not chars:
            wx.MessageBox("You must select at least one character type.", "Error", wx.OK | wx.ICON_ERROR)
            return

        password = "".join(secrets.choice(chars) for _ in range(length))
        self.password_ctrl.SetValue(password)

    def on_copy(self, event):
        if self.password_ctrl.GetValue():
            if wx.TheClipboard.Open():
                wx.TheClipboard.SetData(wx.TextDataObject(self.password_ctrl.GetValue()))
                wx.TheClipboard.Close()
                wx.MessageBox("Password copied to clipboard.", "Success", wx.OK | wx.ICON_INFORMATION)