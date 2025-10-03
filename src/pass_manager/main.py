import wx
import accessible_output2.outputs.auto
from . import database
from . import dialogs

class MainFrame(wx.Frame):
    def __init__(self, *args, **kw):
        super(MainFrame, self).__init__(*args, **kw)
        self.speaker = accessible_output2.outputs.auto.Auto()
        self.db = database.PasswordDatabase("passwords.db")

        self.panel = wx.Panel(self)

        self.entry_list = wx.ListBox(self.panel, style=wx.LB_SINGLE)

        self.add_button = wx.Button(self.panel, label="&Add")
        self.edit_button = wx.Button(self.panel, label="&Edit")
        self.delete_button = wx.Button(self.panel, label="&Delete")

        self.button_sizer = wx.BoxSizer(wx.HORIZONTAL)
        self.button_sizer.Add(self.add_button, 0, wx.ALL, 5)
        self.button_sizer.Add(self.edit_button, 0, wx.ALL, 5)
        self.button_sizer.Add(self.delete_button, 0, wx.ALL, 5)

        self.sizer = wx.BoxSizer(wx.VERTICAL)
        self.sizer.Add(self.entry_list, 1, wx.EXPAND | wx.ALL, 5)
        self.sizer.Add(self.button_sizer, 0, wx.CENTER)
        self.panel.SetSizer(self.sizer)

        self.create_menu()
        self.SetTitle("Password Manager")

        self.Bind(wx.EVT_BUTTON, self.on_add, self.add_button)
        self.Bind(wx.EVT_BUTTON, self.on_edit, self.edit_button)
        self.Bind(wx.EVT_BUTTON, self.on_delete, self.delete_button)
        self.Bind(wx.EVT_LISTBOX_DCLICK, self.on_edit, self.entry_list)

        self.prompt_for_password()

    def create_menu(self):
        menu_bar = wx.MenuBar()
        file_menu = wx.Menu()
        tools_menu = wx.Menu()

        lock_item = file_menu.Append(wx.ID_ANY, "&Lock\tCtrl+L", "Lock the database")
        exit_item = file_menu.Append(wx.ID_EXIT, "E&xit\tCtrl+Q", "Exit application")

        gen_pass_item = tools_menu.Append(wx.ID_ANY, "&Password Generator\tCtrl+G", "Generate a new password")

        menu_bar.Append(file_menu, "&File")
        menu_bar.Append(tools_menu, "&Tools")
        self.SetMenuBar(menu_bar)

        self.Bind(wx.EVT_MENU, self.on_lock, lock_item)
        self.Bind(wx.EVT_MENU, self.on_exit, exit_item)
        self.Bind(wx.EVT_MENU, self.on_generate_password, gen_pass_item)

    def prompt_for_password(self):
        dlg = dialogs.MasterPasswordDialog(self)
        if dlg.ShowModal() == wx.ID_OK:
            password = dlg.get_password()
            try:
                self.db.load(password)
                self.password = password
                self.refresh_entries()
                self.speak("Database unlocked.")
            except Exception as e:
                wx.MessageBox(f"Failed to decrypt database: {e}", "Error", wx.OK | wx.ICON_ERROR)
                self.Close()
        else:
            self.Close()
        dlg.Destroy()

    def refresh_entries(self):
        self.entry_list.Clear()
        for name in sorted(self.db.get_entries().keys()):
            self.entry_list.Append(name)

    def on_add(self, event):
        dlg = dialogs.AddEditEntryDialog(self, title="Add Entry")
        if dlg.ShowModal() == wx.ID_OK:
            values = dlg.get_values()
            self.db.add_entry(values["name"], values)
            self.db.save(self.password)
            self.refresh_entries()
            self.speak(f"Entry {values['name']} added.")
        dlg.Destroy()

    def on_edit(self, event):
        selection = self.entry_list.GetSelection()
        if selection == wx.NOT_FOUND:
            return

        name = self.entry_list.GetString(selection)
        entry = self.db.get_entries()[name]

        dlg = dialogs.AddEditEntryDialog(self, title="Edit Entry", entry=entry)
        if dlg.ShowModal() == wx.ID_OK:
            values = dlg.get_values()
            self.db.remove_entry(name) # Remove old entry if name changed
            self.db.add_entry(values["name"], values)
            self.db.save(self.password)
            self.refresh_entries()
            self.speak(f"Entry {values['name']} updated.")
        dlg.Destroy()

    def on_delete(self, event):
        selection = self.entry_list.GetSelection()
        if selection == wx.NOT_FOUND:
            return

        name = self.entry_list.GetString(selection)
        if wx.MessageBox(f"Are you sure you want to delete '{name}'?", "Confirm Delete", wx.YES_NO | wx.ICON_QUESTION) == wx.YES:
            self.db.remove_entry(name)
            self.db.save(self.password)
            self.refresh_entries()
            self.speak(f"Entry {name} deleted.")

    def on_generate_password(self, event):
        dlg = dialogs.PasswordGeneratorDialog(self)
        dlg.ShowModal()
        dlg.Destroy()

    def on_lock(self, event):
        self.entry_list.Clear()
        self.db = database.PasswordDatabase("passwords.db")
        self.speak("Database locked.")
        self.prompt_for_password()

    def on_exit(self, event):
        self.Close()

    def speak(self, text):
        self.speaker.speak(text)

class App(wx.App):
    def OnInit(self):
        self.frame = MainFrame(None, title="Password Manager")
        self.frame.Show()
        return True

if __name__ == "__main__":
    app = App(clearSigInt=True)
    app.MainLoop()