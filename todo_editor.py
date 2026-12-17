"""Native macOS reminder editor."""

import time
import AppKit as A
import objc


class TodoEditor(A.NSObject):
    @objc.python_method
    def start(self, row, callback, appearance):
        self.row = row
        self.callback = callback
        self.panel = A.NSPanel.alloc().initWithContentRect_styleMask_backing_defer_(
            ((0, 0), (390, 350)),
            A.NSWindowStyleMaskTitled | A.NSWindowStyleMaskClosable,
            A.NSBackingStoreBuffered,
            False,
        )
        panel = self.panel
        panel.setReleasedWhenClosed_(False)
        panel.setTitle_("编辑待办" if row else "新建待办")
        panel.setLevel_(A.NSFloatingWindowLevel + 2)
        panel.setHidesOnDeactivate_(False)
        panel.setAppearance_(appearance)

        def add(view, x, y, w, h):
            view.setFrame_(((x, y), (w, h)))
            panel.contentView().addSubview_(view)
            return view

        def button(label, action, x, y, w):
            return add(
                A.NSButton.buttonWithTitle_target_action_(label, self, action),
                x,
                y,
                w,
                32,
            )

        def label(text, y):
            return add(A.NSTextField.labelWithString_(text), 22, y, 340, 19)

        label("标题", 312)
        self.title = add(A.NSTextField.new(), 22, 278, 346, 29)
        self.title.setPlaceholderString_("需要提醒你做什么？")
        self.title.setStringValue_(row["title"] if row else "")
        label("详情（选填）", 250)
        scroll = add(A.NSScrollView.new(), 22, 173, 346, 72)
        scroll.setBorderType_(A.NSBezelBorder)
        scroll.setHasVerticalScroller_(True)
        self.details = A.NSTextView.alloc().initWithFrame_(
            ((0, 0), scroll.contentSize())
        )
        self.details.setRichText_(False)
        self.details.setTextContainerInset_((4, 4))
        self.details.setFont_(A.NSFont.systemFontOfSize_(13))
        self.details.setString_(row["details"] if row else "")
        scroll.setDocumentView_(self.details)
        label("提醒时间", 144)
        self.date = add(A.NSDatePicker.new(), 20, 108, 350, 30)
        self.date.setDatePickerStyle_(A.NSTextFieldAndStepperDatePickerStyle)
        self.date.setDatePickerElements_(
            A.NSYearMonthDayDatePickerElementFlag | A.NSHourMinuteDatePickerElementFlag
        )
        self.date.setDateValue_(
            A.NSDate.dateWithTimeIntervalSince1970_(
                row["due"] if row else int(time.time() // 60 + 10) * 60
            )
        )
        for i, (name, minutes) in enumerate(
            [("10 分钟后", 10), ("1 小时后", 60), ("明天 9 点", 0)]
        ):
            button(name, "quick:", 16 + i * 118, 72, 117).setTag_(minutes)
        if row:
            button("删除", "deleteTodo:", 16, 15, 75)
        button("取消", "cancel:", 192, 15, 80).setKeyEquivalent_("\x1b")
        button("保存", "saveTodo:", 272, 15, 101).setKeyEquivalent_("\r")
        panel.center()
        panel.makeFirstResponder_(self.title)
        A.NSApp.activateIgnoringOtherApps_(True)
        panel.makeKeyAndOrderFront_(None)

    def quick_(self, sender):
        mins = sender.tag()
        if mins:
            stamp = int(time.time() // 60 + mins) * 60
        else:
            now = time.localtime()
            stamp = time.mktime(
                (now.tm_year, now.tm_mon, now.tm_mday + 1, 9, 0, 0, 0, 0, -1)
            )
        self.date.setDateValue_(A.NSDate.dateWithTimeIntervalSince1970_(stamp))

    def cancel_(self, sender):
        self.panel.close()

    def deleteTodo_(self, sender):
        if self.callback(self.row, "delete"):
            self.panel.close()

    def saveTodo_(self, sender):
        self.panel.makeFirstResponder_(None)
        due = int(self.date.dateValue().timeIntervalSince1970())
        if not self.row or due != self.row["due"]:
            due = due // 60 * 60
        if self.callback(
            self.row, "save", self.title.stringValue(), self.details.string(), due
        ):
            self.panel.close()
