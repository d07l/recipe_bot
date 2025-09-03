import telebot
from telebot import types
import pandas

bot = telebot.TeleBot('TOKEN', parse_mode="HTML")

recipe_df = pandas.read_excel('ультрабаза.xlsx')

products_list = []
book = {}
links = {}

for line in recipe_df['ings']:
    if not isinstance(line, float):
        lst = line.split("_")
        for ing in lst:
            products_list.append(ing)

products_list = set(products_list)

aaa = recipe_df[['ings', 'title']]
book_temp = dict(zip(aaa['title'],aaa['ings']))

for k, v in book_temp.items():
    titles = k.strip()
    products = v.split('_')
    book[titles] = products

bbb = recipe_df[['link', 'title']]
links_temp = dict(zip(bbb['title'], bbb['link']))

for k, v in links_temp.items():
    titles = k.strip()
    links[titles] = v

products = ""
allergies = ""
user_list_raw = []

@bot.message_handler(commands=['start'])
def start(message):
    markup = types.ReplyKeyboardMarkup(resize_keyboard=True)
    btn1 = types.KeyboardButton("Помощь")
    btn2 = types.KeyboardButton("Найти рецепт")
    markup.add(btn1, btn2)
    bot.send_message(message.chat.id, text="Привет, {0.first_name}! Этот бот помогает найти рецепты. Для более подробной информации воспользуйтесь кнопкой 'Помощь'".format(message.from_user), reply_markup=markup)

@bot.message_handler(content_types=['text'])
def get_text_messages(message):
    if message.text == "Помощь":
        bot.send_message(message.from_user.id,
                         """Инструкция:
1. Введите продукты, которые хотите использовать в приготовлении. Важно: продукты должны быть написаны без ошибок и перечислены через запятую, в любом регистре
2. Чат-бот предложит Вам рецепты, имеющиеся в базе данных, которые Вы можете приготовить по желанию.
3. Чтобы просмотреть подробный рецепт, нажмите на кнопку с названием этого рецепта и перейдите на сайт
4. Если чат-бот не может распознать продукт, то проверьте правильность его написания.
5. Если Вы хотите начать сначала и посмотреть рецепты с другими продуктами, то нажмите кнопку "Найти рецепт".
6. Приятного аппетита! =)
""")
        bot.send_message(message.from_user.id, 'Чтобы начать, нажми кнопку "Найти рецепт"!')
    elif message.text == "Найти рецепт":
        bot.send_message(message.from_user.id, "Введите продукты через запятую")
        bot.register_next_step_handler(message, get_products)
    else:
        bot.send_message(message.from_user.id, "Я тебя не понимаю. Нажми кнопку 'Помощь'")


def get_products(message):
    global products
    global allergies
    global book
    global user_list_raw

    if message.text == "Помощь":
        bot.send_message(message.from_user.id,
                         """Инструкция:
1. Введите продукты, которые хотите использовать в приготовлении. Важно: продукты должны быть написаны без ошибок и перечислены через запятую, в любом регистре
2. Чат-бот предложит Вам рецепты, имеющиеся в базе данных, которые Вы можете приготовить по желанию.
3. Чтобы просмотреть подробный рецепт, нажмите на кнопку с названием этого рецепта и перейдите на сайт
4. Если чат-бот не может распознать продукт, то проверьте правильность его написания.
5. Если Вы хотите начать сначала и посмотреть рецепты с другими продуктами, то нажмите кнопку "Найти рецепт".
6. Приятного аппетита! =)
""")
        bot.send_message(message.from_user.id, 'Чтобы начать, нажми кнопку "Найти рецепт"!')
        bot.register_next_step_handler(message, get_text_messages)
        return 0

    user_list_ng = []
    user_list = []

    products = message.text
    user_list_raw = products.split(", ")

    for item in user_list_raw:
        item = item.lower().strip()
        user_list_ng.append(item)

    not_goods = []

    global products_list
    for ingredient in user_list_ng:

        if ingredient in products_list:
            user_list.append(ingredient)
        else:
            not_goods.append(ingredient)

    if not_goods:
        bot.send_message(message.from_user.id, f'Извините, в нашей книге нет блюд с такими продуктами: "{not_goods}" :(')



    suitable = []
    user_set = set(user_list)
    if user_set:
        for k, v in book.items():
            set_v = set(v)
            if user_set.issubset(set_v):
                suitable.append(k)

    if suitable:

        button_meal = types.InlineKeyboardMarkup()

        n = 50

        for i in suitable:
            meal_url = links[i]
            meal = types.InlineKeyboardButton(f'{i}', url=meal_url)
            button_meal.add(meal)
            n = n-1
            if n == 0:
                break


        bot.send_message(message.from_user.id, 'Я подобрал для вас следующие блюда:', reply_markup=button_meal)

        bot.send_message(message.from_user.id, 'Чтобы подобрать еще блюдо, нажми кнопку "Найти рецепт"')

    else:
        bot.send_message(message.from_user.id,
                         'Блюд с такой комбинацией продуктов не найдено! Пожалуйста, воспользуйтесь кнопкой "Найти рецепт" еще раз.')


bot.polling(none_stop=True, interval=0)
