#ifndef RTSP_LOGS_H
#define RTSP_LOGS_H

#include <mysql/mysql.h>

#define DB_HOST_BAN "voip.alip.be"
#define DB_USER_BAN "u_flux_RSTP"
#define DB_PASS_BAN "#flux_RSTP#!!"
#define DB_NAME_BAN "EAGLE_local"

// Struct for a log record
typedef struct {
    char ip_address[46];
    int port;
    char timestamp[20]; // "YYYY-MM-DD HH:MM:SS"
    char status[11];
} RtspLog;

// Function prototypes
MYSQL *db_connect();
void db_close(MYSQL *conn);
char *current_time_func();
int insert_rtsp_log(MYSQL *conn, RtspLog *log);

#endif
