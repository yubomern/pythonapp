#include <crow.h>

int main()
{


    crow::simpleApp app  ;
    CROW_ROUTE (app , "/") ([](){
         std::string  res = "hello  firstapp " ;
    }) ;

     CROW_ROUTE(app, "/<string>")([](std::string name) {
        auto page = crow::mustache::load("fancypage.html");
        crow::mustache::context ctx({ {"person", name} });
        return page.render(ctx);
     });
    CROW_ROUTE(app, "/modulo/<int>/<int>")([](int a, int b) {
        std::string res = "Answer of " + std::to_string(a) + " modulo " + std::to_string(b) + " is " + std::to_string(a % b);
        return res;
    });
 app.port(1808).multithreaded().run();
}