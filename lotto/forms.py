from django import forms


class ManualTicketForm(forms.Form):
    numbers = forms.CharField(
        label="수동 번호",
        help_text="1~45 사이 숫자 6개를 쉼표로 입력하세요. 예: 3,11,19,25,32,44"
    )

    def clean_numbers(self):
        data = self.cleaned_data['numbers']

        # 사용자가 한글 쉼표, 전각 쉼표, 공백 등을 입력해도 처리되도록 정리
        data = data.replace('，', ',')
        data = data.replace('、', ',')
        data = data.replace(' ', '')

        try:
            numbers = [int(num) for num in data.split(',') if num != '']
        except ValueError:
            raise forms.ValidationError("숫자와 쉼표만 입력해야 합니다. 예: 3,11,19,25,32,44")

        if len(numbers) != 6:
            raise forms.ValidationError("번호는 정확히 6개여야 합니다.")

        if len(set(numbers)) != 6:
            raise forms.ValidationError("중복 번호는 사용할 수 없습니다.")

        for number in numbers:
            if number < 1 or number > 45:
                raise forms.ValidationError("번호는 1부터 45 사이여야 합니다.")

        numbers.sort()
        return ",".join(map(str, numbers))