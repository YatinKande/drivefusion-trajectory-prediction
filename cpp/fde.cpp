// Independent FDE computation on saved prediction CSV. C++17, standard library only.
#include <cmath>
#include <fstream>
#include <iostream>
#include <map>
#include <sstream>
#include <string>
#include <vector>
int main(int argc,char** argv){
 if(argc!=2){std::cerr<<"usage: fde predictions.csv\n"; return 1;}
 std::ifstream file(argv[1]); if(!file){std::cerr<<"cannot open CSV\n";return 2;}
 std::string line; std::getline(file,line); std::map<std::string,std::pair<double,int>> totals;
 while(std::getline(file,line)){std::stringstream ss(line); std::vector<std::string> v;std::string item;while(std::getline(ss,item,','))v.push_back(item);if(v.size()!=8) return 3;if(std::stoi(v[3])!=10)continue;auto& t=totals[v[0]];t.first+=std::hypot(std::stod(v[4])-std::stod(v[6]),std::stod(v[5])-std::stod(v[7]));++t.second;}
 for(auto& [name,t]:totals)std::cout<<name<<": FDE "<<t.first/t.second<<" m ("<<t.second<<" windows)\n";
}
